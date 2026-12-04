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
| Q-172 | The exact-run difference count on P-14's search years (MEASURES section 6), a clean run, counts only | lead | queued (E-232) | E-232 | heavy | 0 | E-232 |
| Q-179 | Q-173 merged with the O-7 pins' SUPERSEDED fill; every shared identity re-held once at that commit | lead | queued (E-246) | Q-173, Q-178 | heavy | 0 | E-246 |
| Q-187 | H3: the three-way test's null calibration and power runs (heavy, parts of 8 h at most) | lead | running (E-310: the stop's report audited, PASS WITH NOTES, collected; A3, the stress and the smaller-J report remain deferred by their rulings) | Q-167 stands, Q-170, H3's pin | heavy | 0 | E-246 |
| Q-188 | H4: the re-baseline -- the four baselines through the journey scorecard on the search years (the first real reading) | lead | held (E-289; E-326: H4-B stays on TB at 2 workers, as H4's pin fixes it) | Q-184 pinned, Q-185, Q-187, Q-172's search_cut | heavy | 0 | E-246 |
| Q-189 | W42-R2 applied to H4's readings (`scripts/wave42_r2_apply.py`, pinned E-299); the limits, budgets, weights and delta* pinned in one row before the survey | lead | queued (E-299) | Q-188, Q-221, Q-243 (E-339) | light | 0 | E-246, E-296, E-299 |
| Q-190 | The Wave 5 Topstep design survey, then the MFFU and Lucid surveys | lead | queued (E-246) | Q-186, Q-189, Q-168 stands, Q-177, Q-180, Q-181 | heavy | 0 | E-246 |
| Q-191 | O-7's builds RD-06 to RD-10 on the search years (each with its own identity), then their readings | wt-firms | queued: pinned (E-268 to E-272), builds next | Q-178, Q-172's search_cut | light, then heavy | 0 | E-246 |
| Q-198 | The sizing experiment on the three-way runner (after its follow-up) | wt-three | queued (E-255) | Q-187 | light | 0 | E-255 |
| Q-201 | Narrow the reader's `identity` route to the seal (the red team's NOTE-1, READER_Q194): a ruling on the existing identity rows first | lead | queued (E-267) | Q-194 | light | 0 | E-267 |
| Q-202 | Two heavy pipeline tests red since Q-158 at the latest (`test_q35_openings`, `test_user_spend::test_the_pipeline_on_four_starts`): a failure on record, diagnosed | wt-verify | queued (E-267) | Q-194 | light | 0 | E-267 |
| Q-203 | Wire A15 (Routing from a design) and A17 (`state_risk`) into the executor, then release the hold | wt-levels | queued (E-261) | Q-200 | light | 0 | E-261 |
| Q-205 | The playbook's live path: a declared live calendar and a caller that passes the day's bars | wt-play | queued (E-267) | Q-175 | light | 0 | E-267 |
| Q-206 | A guard on bare-name imports of the four shared script names (the Q-204 root cause) | wt-report | queued (E-273) | Q-204 | light | 0 | E-273 |
| Q-188b | H4's fixes after the audit and the re-check: F-3 (the sigma-rule drops) diagnosed first, B-1, F-2's coin identity, B-2's exact-run classification, tests that can fail, rc-3 disk, labels, the worker-count lever, P-15 p5's re-run | wt-h4fix | running (E-306: the follow-up merged; P-14's and P-15's merges ran, held; F-2 and B-2 await the Mac's parts) | Q-188 | light | 0 | E-289 |
| Q-188d | The price-level scan's findings on the merged H4-B files (`be_open`'s name rule; the ratio-pair rules on reading and trade columns): each column diagnosed from its defining code, no value read; a price level kept out of anything committed, a false positive allow-listed with its reason | wt-h4fix | queued (E-309) | Q-188c | light | 0 | E-309 |
| Q-214 | The first design search's draft, `DRAFT_F-13` (Topstep NQ survey), W42-R1's values blank | wt-fs1 | running (E-311: the gatekeeper passed the content; the pin waits on Q-189's fill, H3-D (Q-235), the build before the pin (Q-234) and Q-150's brief) | - | light | 0 | E-290 |
| Q-217 | The test-encoding defect: `_git` helpers decode `git show` with utf-8 (in Q-188b) | wt-h4fix | running (E-289) | - | light | 0 | E-289 |
| Q-220 | The race's law and draws made faster in `extended/` under a refusing bit-for-bit identity (and the per-lane SharedDayDraws rebuild) | - | queued (E-292) | Q-219 | light | 0 | E-292 |
| Q-223 | F-13's exact-bound screen: gate keys on the trade table before the campaign; plateau gate-first; lazy real-path arms; baseline arms once per protocol; identities S-I1 to S-I3 | wt-survey | running (E-329: built with Q-234's reading call on wt/wt-survey, the red team's review stands; its fix round committing) | Q-215, Q-189 | light (S-I3's real-bar part heavy) | 0 | E-294 |
| Q-224 | MEASURES rows 28 and 29's stress arms (missed, late, worse fills) for F-13's finalists, as declared in F-13 | - | queued (E-294) | F-13's pin | light | 0 | E-294 |
| Q-225 | Parameterised trigger sources (the breakout's k, the marks' step and window), each with a shift-invariance test | - | queued (E-294) | Q-215 | light | 0 | E-294 |
| Q-234 | F-13's build before the pin: the draft's head items 2 to 11 (`extended/survey_parts.py` first, then the runner's boundary calls, the keep rule, the stress arms and the rest as listed), each built with its tests and mutants, reviewed and merged; then the survey-spec hashes filled and the deciding-files line re-checked | wt-fs2 | running (E-325: the draft fills at wt/wt-fs1 fb654d6 blocked at the red team on the plateau rule; remedy (a) ruled and built, cycle 1 of 2; then the red team re-reads the draft and the plateau change) | Q-214 content passed | light | 0 | E-311 |
| Q-234a | BEA's GDP release calendar 2020-01-02 to 2026-07-16 (F-13 item 7): each bea.gov page re-fetched raw, every date and address of the scout's note checked, written as a data file with its sources and its loader's test; verified under its own row before it is loaded | wt-fs2 | done (E-334) | Q-234 | light | 0 | E-313 |
| Q-235 | H3-D's declaration, `prereg/H3_three_way_deciding.md` (the plants, generator and replicate counts, its seeds by role), red-team read and pinned; cited by F-13 by sha256 | wt-h3a | held (E-329, E-330: the trimmed design does not fit, at the real rate by far; the operator decides H3-D's course) | Q-187's stop, Q-233 | light | 0 | E-311 |
| Q-236 | The records commit's test scope (E-207, an efficiency study, nothing changed until ruled): find by measurement every test whose result can depend on a record or a document (the four record files, `docs/`, `prereg/`): a static scan for reads, then each candidate file mutated and the whole fast tier run once against it; the proposal -- a tree whose change is records and documents only runs that measured set, any other change the full fast tier -- adopted only with the evidence, a decoy control and a red-team read | wt-verify | held (E-333; folded into Q-240) | - | light | 0 | E-313 |
| Q-237 | The vectorised Topstep path for H3-D (E-319 (2)): its rate measured on a Topstep fixture first (a go-no-go), then admitted only by a tolerance-zero path-for-path identity to TB on Topstep's rules, branch fixtures for every rule branch, a mutant for each rule, a standing sampled TB audit in every run that uses it, and the red team's read before the merge | wt-verify | done (E-330: the real-job identity holds at tolerance zero; merged; its real rate re-prices H3-D, escalated) | - | light | 2 | E-319 |
| Q-238 | Q-237's fast path widened to F-13's design options (the evaluation's TierSizedDraw, room cap and stand-aside, the lever path's A10 and A12, `able` routing) under its own tolerance-zero identity to TB and the lever path, fixtures and mutants for each new branch, then wired as F-13's stage-1 screen evaluator (E-326 (3)); the existing replay path serves meanwhile | wt-verify | built and merged (E-336); its real-bar identity queued | Q-237 | light | 0 | E-326 |
| Q-239 | The clean-run guard (E-329 (4)): `extended/results.py` `clean_run_problem` accepts only the checkout `run_clean.py` made (its own stamp naming the commit, HEAD at that commit, the tree clean), with a refusing test of a tree placed under `stage2-extended-runs` with the marker; `fasttier_lock.is_main_worktree` stops reading such a clone as the lead's tree | wt-verify | running inside Q-245 (E-339) | - | light | 0 | E-329 |
| Q-240 | The test architecture (E-333 (3), re-scoped by E-339 (1)): a `records` pytest marker and a static guard so a records-only commit runs only the records' checks, and a `pytest --durations=60` clean-up; with Q-236's F1 and F2 in the same round (the single-helper hunt dropped) | wt-hook | running on wt-verify (E-344), FULL | - | light | 0 | E-333, E-339 |
| Q-241 | H3-D redesigned under the compute-first gate (E-333 (2)): pilot-and-scale with a full-J validation subset, start striding, D1 by exchangeability, larger lane batches, the Mac; a plan and its costing, no run | wt-h3a | review (E-337; R2 with the operator) | Q-237 | light | 0 | E-333 |
| Q-242 | The Mac run agent reports itself: heartbeat on `mac/status`, its own dead run diagnosed and marked, run memory recorded, launchd keys, self-update; `scripts/mac_watch.py --loop` waking the lead on events only | wt-mac | done (E-335); installed on the Mac by the operator's chat | - | light | 0 | E-335 |
| Q-243 | The Mac guard reads H4-B's schema (E-338 (3)): the price-level check in `scripts/mac_agent.py` tells declared count, day and dollar columns from price columns by the files' declared schema, never by loosening the price test; refusing tests (a real and a planted price column still refused); a path to re-check and push an acknowledged, already-computed run without recomputing; the red team reads it before merge | wt-mac | done (E-342) | - | light | 0 | E-338 |
| Q-244 | The lanes-per-call bench (Q-241's R2 safeguard): c(L) and peak(L) up to 4,096 lanes a call on the fast path, a measurement not a result; real-bar timing, if needed, under the lock | wt-verify | superseded (E-339 (4): part of Q-247's pilot) | - | light | 0 | E-338 |
| Q-245 | The commit gate and the launch chain (E-339 (1)), with Q-239: `install_hooks.py` refuses any tree but master's HEAD; E-326 (4)'s two-worker fast-tier calibration merged; `stop_column_check.py`'s cheap refusals first and `--preflight` on the heavy runners; the PC chain in `scripts/` with tests, quoting, `run_lock`'s memory check and a retry on exit 3 or 4 | wt-verify | done (E-343) | - | light | 0 | E-339 |
| Q-246 | F-13's pass-line fixes before its pin (E-339 (2)), with Q-214's pin round: the plateau on continuous and integer levers only, categorical toggles reported beside; the realised-risk gate a calibrated share-of-units rule; toggles kept out of the finalist order rule; the surrogate described as a local search (P2-8) | wt-fs1 | done (E-344) | - | light | 0 | E-339 |
| Q-247 | F-13's runtime before its pin (E-339 (4)): a measured one-design pilot (heavy, the PC chain) and T by part; plateau re-reads at 16 indices; a zero-edge ceiling prune; multiprocessing within a round with a serial identity test; per-round checkpoint and resume; the fast-adapter or parallel-replay choice by T | wt-fs1 | done (E-347); the pilot's run and the evaluator choice owed | Q-246 | light | 0 | E-339 |
| Q-248 | H3-D right-sized (E-339 (3)): J with c_h * sqrt(Q) <= delta*/4, the freed compute on D2 and a small-J pass-line simulation across resampled histories with the era spread; amends Q-241's plan | wt-h3a | queued (E-339) | Q-189 | light | 0 | E-339 |
| Q-249 | The held-out test's form (E-339 (2)): limits relative to the baselines re-read on the held-out years plus a pinned margin; Holm across the finalists with the selection shrinkage beside; a successor to the pinned W42-R2, red-teamed; owed before F-HT | lead | queued (E-339) | - | light | 0 | E-339 |
| Q-250 | The Mac agent holds `caffeinate -s` (in place of `-i`) for the whole of each run, from before the run starts to after its push, so the Mac never sleeps on its charger mid-run and no operator setting is needed; with its test (E-340, P4-10 (b)) | wt-mac | done with Q-258 (E-345) | Q-243 | light | 0 | E-340 |
| Q-251 | Quiet output and decision latency (E-340, G-7, G-11): agents' pytest `-q --tb=line` with full tracebacks to a log; the hook's one-line verdict and log path (output only); `scripts/status.py` prints the days since the last decision-changing reading and the next reading with its planned date | wt-verify | queued (E-340), after Q-245 | Q-245 | light | 0 | E-340 |
| Q-252 | The pin lint (E-340, P5-5): a declaration cannot be pinned without a measured c and a total T within 48 hours, or an E-326 brief on record; a refusing test | wt-verify | queued (E-340), after Q-251 | Q-245 | light | 0 | E-340 |
| Q-253 | The safeguard-slimming batch (E-340, G-2): each over-built layer listed with its cost in hours and what it protects, for the operator's ruling; nothing removed without it | lead | queued (E-340), after F-13's pin | - | light | 0 | E-340 |
| Q-254 | One realistic-human stress arm (E-340, G-13 / B-005): a session missed with probability q, late entries L + U(0, 5) min; beside, never deciding; F-13's finalists only, priced under E-333 | wt-fs1 | deferred (E-340) until F-13 has finalists | Q-214 | light | 0 | E-340 |
| Q-255 | Prune run checkouts whose outputs are collected into master (never H4-B's, never a failed run's record) | lead | queued (E-340) | - | light | 0 | E-340 |
| Q-256 | The three-firm link's decision brief to the operator (E-340, G-5): dates and each option's statistical cost, including Topstep spending NQ's held-out years alone | lead | deferred (E-340) until a Topstep finalist exists | Q-214 | light | 0 | E-340 |
| Q-257 | The baselines' sample journeys exported to the operator's Campaign Studio (`Stage 2C - Campaign Studio`, its trade-log CSV and day set): three journeys a baseline by a fixed declared draw, real entries and bracket levels, exits at the zero-edge coin's level, named zero-edge; a settings note a baseline; the full measured figures beside from the result files; prices never committed; exploratory, decides nothing | lead (a heavy short job under the lock) | P-14 and P-15 exported (E-346); coin and P-16 after the Mac's parts | Q-188b for coin and P-16 | heavy | 0 | E-340 |
| Q-258 | The Mac ships large result files compressed (E-343): outputs committed as deterministic gzip after the guard scans the raw CSVs, an unpushed ref declined for size rebuilt on the next wake without a manual step, the collector checking raw and compressed sha256; with Q-250 | wt-mac | done (E-345) | - | light | 0 | E-343 |
| Q-259 | Hook and chain hardening (E-343): the installed hook checks its own bytes against master's blob and runs master's committed scripts, never a tree's uncommitted copies (Q-245's m-1, m-11); `pc_chain` skips a run on record only when its stamp names the plan's commit and command (n-1); the chain's own exit codes kept apart from the runs' (n-2); Q-258's minors m-1 to m-5 and m-7 (E-345), with its staged follow-up tests; `run_clean --remove` retries a permission-denied removal of the checkout's git directory (OneDrive), and `pc_chain`'s pre-flight clean-up tolerates it (E-347) | wt-verify | queued (E-343), after Q-240 | Q-245 | light | 0 | E-343 |
| Q-260 | The stricter clean-run check (`extended/clean_stamp.py`) wired into the frozen guards of `extended/results.py` and `extended/reader.py` by a successor pin to W42-R1/R2 (E-343) | wt-verify | queued (E-343), after F-13's pin | Q-245 | light | 0 | E-343 |
| Q-261 | Diagnose the slow `test_the_pipeline_on_four_starts` (tests/test_q35_openings.py, tests/test_user_spend.py) failing at the reader's authorisation (held-out rule 3, no verdict row): a stale test or a real refusal; the failure stays on record (E-343) | scout | queued (E-343) | - | light | 0 | E-343 |
| Q-262 | The Mac's status carries each recheck's outcome and refusal reason (finding names only); the watcher reports a refused recheck once each origin/master (E-347) | wt-mac | running (E-347), LIGHT | Q-258 | light | 0 | E-347 |
| Q-263 | F-13's runtime follow-up before the survey runs (E-347): Q-247's fix-check minors f-1 (an unpicklable worker exception is a refusal, never a crash; `HeldOutRefused`/`SupersededRefused` made picklable), f-2 (a deterministic worker MemoryError re-run serially once, then spent), f-3, f-4, f-5, f-6 | wt-fs1 | queued (E-347) | Q-247 | light | 0 | E-347 |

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

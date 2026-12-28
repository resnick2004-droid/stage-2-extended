# Task queue

> **Active control board (E-481):** Live work is tracked in [`ROADMAP.md`](ROADMAP.md), [`pipeline-map.html`](pipeline-map.html), and the exact per-step playbook [`docs/PIPELINE_SPEC.md`](docs/PIPELINE_SPEC.md); the autonomous Feature Factory tracks its active rounds in `research/edge_loop/` (`STATE.md`, `LEDGER.csv`, `LEDGER.md`, `BACKLOG.md`). The Phase 1 rows below are paused legacy Topstep items (`E-453`), kept on record until unpaused or archived by operator approval.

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
| Q-235 | H3-D's declaration, `prereg/H3_three_way_deciding.md` (the plants, generator and replicate counts, its seeds by role), red-team read and pinned; cited by F-13 by sha256 | wt-h3a | held (E-329, E-330: the trimmed design does not fit, at the real rate by far; the operator decides H3-D's course) | Q-187's stop, Q-233 | light | 0 | E-311 |
| Q-241 | H3-D redesigned under the compute-first gate (E-333 (2)): pilot-and-scale with a full-J validation subset, start striding, D1 by exchangeability, larger lane batches, the Mac; a plan and its costing, no run | wt-h3a | review (E-337; R2 with the operator) | Q-237 | light | 0 | E-333 |
| Q-248 | H3-D right-sized (E-339 (3)): J with c_h * sqrt(Q) <= delta*/4, the freed compute on D2 and a small-J pass-line simulation across resampled histories with the era spread; amends Q-241's plan | wt-h3a | queued (E-339) | Q-189 | light | 0 | E-339 |
| Q-249 | The held-out test's form (E-339 (2)): limits relative to the baselines re-read on the held-out years plus a pinned margin; Holm across the finalists with the selection shrinkage beside; a successor to the pinned W42-R2, red-teamed; owed before F-HT | lead | queued (E-339) | - | light | 0 | E-339 |
| Q-297 | The combined survey's declaration (E-384 (1), E-385's bounds, E-410's rulings): triggers `p14` and `rl3` (F-15's short list empty, E-409); risk per trade at most 3 viable levels; per-phase R:R as at most 4 archetypes; the daily loss limit on/off; rotation and sizing at most 2 settings; staged pruning; its news handling declared; the cell count and cost computed under E-333 before drafting; challenger brief, one red-team review, the gatekeeper's pin | lead | paused (E-453, the operator): running (E-413): the draft passed the red team; the pin waits for its pre-pin build Q-297b | E-409, Q-203c, Q-282 | light | 0 | E-384, E-385, E-409 |
| Q-297b | The combined survey's pre-pin build (child 2 of Q-297, E-413): the draft's head items 2 to 19 built and tested as the text states them, the deciding-files line amended last; its heavy parts (the resolution-map re-run, the identities, item 19's bar-reading test) run by the lead as clean runs under `run.lock`; then the pin | wt-features, wt-levels | paused (E-453, the operator): running (E-416 to E-420): built, fixed and the B-I identities held; next the pin's one review, the gatekeeper and the pin (F-16) | E-413 | light (its runs heavy) | 0 | E-410, E-411, E-412, E-413 |
| Q-267 | F-13's survey split across the PC and the Mac (E-349): designs partitioned, journals merged, equal to one machine's bytes | wt-fs1 | held (E-384): the Mac runs heavy partitions of the final combined survey when needed | Q-264, the pilot's T | light | 0 | E-349 |
| Q-298 | The operator's checkpoint (2026-12-14): one design run alone through the survey's engine (exploratory, decides nothing, never the survey's once), exported to Campaign Studio -- its journeys and a per-signal outcome table (one row per signal: date, session, alert and entry time, side, stop ticks, news flags; per w 0.75, 1, 1.5, 2, 3: walked result, exit time, R after costs; no price column); the operator reviews before the go row | wt-features (tool), lead (run) | paused (E-453, the operator): running (E-419 to E-421): two new exports run, audited (0 FAIL) and loaded in the Studio; the operator's review next | the pin; Q-301 | heavy (one design) | 0 | E-418 |
| Q-302 | Idle-reason count on the survey's engine (busy / no signal / news / out of room / A3), counts only, search years (D-652 (7)) | worker | paused (E-453, the operator): queued (after the survey) | F-16's run | light, then one short heavy | 0 | E-418 |
| Q-303 | Next family: the one-position rule as a lever keeping no-opposite (same-direction overlap, no 5-minute gap; E-210 m-2's joint redraw first); late sessions only for phases whose w resolves there; the below-1:1 evaluation set (parked, D-316); MEASURES.md amended first (time to first payout, executions per day, fees per payout) | lead + worker | paused (E-453, the operator): queued (after the survey) | Q-302 | heavy | 0 | E-418 |
| Q-306 | The state solve (E-422 #1-5, #20, #21): Stage 2's state DP and derived slot rent rebuilt on this survey's conditions; every account state's action decided by measured outcomes (evaluation at low room: close or trade what is left at 1:1/1:2/1:3; funded after the opening incl. collect; the opening; payout timing; the paid phase); validated on the real paths against the simple rules; the revised grid | lead + worker | paused (E-453, the operator): built (E-431); Q-306b merged (E-435); Q-306c merged (E-439); identities held (E-438); B collected (E-440); C collected (E-441); the $25-grid check failed, re-solve ruled (E-442); Q-306d merged (E-443); the K = 12 check failed (E-445); the export rule (E-444), Q-306e/f merged (E-446), v1b tables collected (E-447); v1b exports audited, the close ruled (E-448), merged (E-449), v1c tables collected (E-451); v1c exports collected, audit FAILs diagnosed as the audit's (E-452); when lifted: the audit fix, the re-audit, the Studio | E-422 | heavy (to be computed) | 0 | E-422 |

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

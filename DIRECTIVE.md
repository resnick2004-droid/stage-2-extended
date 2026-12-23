# DIRECTIVE -- the lead's standing orders

The lead orchestrator's standing orders: **Parts 1, 3, 5 and 6 of the bootstrap**, first taken verbatim (`docs/BOOTSTRAP_NEW_REPO_ORCHESTRATOR.md`,
copied byte-exact from Stage 2 commit a5708aa; sha256 in E-005). They are not edited here except where a decision row amends them in place (E-203: Parts 1 and 6.2's latency; E-210: the journey objective in Parts 3, 5 and 6; E-221: the lead's rulings in Part 3, 6.3 C and "A candidate"); every such amendment is listed in the table below.

**How the text maps onto this repository** (E-005; the text below is left as written, except the amendments in place that the table's last three rows list):

| the bootstrap says | here |
|---|---|
| decision rows `D-nnn`, a worker's proposed row `D-NNN` | this repository's rows are **E-nnn** (E-001); Stage 2's are cited as "Stage 2 D-nnn" |
| `main` | `master` |
| `OPERATOR_SETUP.md` | `docs/OPERATOR_SETUP.md` |
| `TASK_QUEUE.md`, `STATUS.md`, `PROGRESS.md` | at the repository root |
| `%LOCALAPPDATA%\<repo>-wt\<name>` | `%LOCALAPPDATA%\stage2-extended-wt\<name>` (branch `wt/<name>`) |
| `%LOCALAPPDATA%\<repo>-runs\` | `%LOCALAPPDATA%\stage2-extended-runs\` |
| the row to beat P-14, the family level 0.05/(k(k+1)) | the baselines -- naive coin harvesting, P-14, P-15, P-16, each under the design's convention -- and the level 0.05 / (k (k + 1)), one k per held-out test, as `CHARTER.md` sections 3.7-3.8 fix them (E-001: the program's first family here was k = 10; the next k is 13) |
| Part 3: P primary, payouts per fee dollar the screening target | **amended by the operator (E-008; then E-207, E-210; E-221 by the operator's delegation), and Part 3 rewritten in place:** a design is judged on the user's journey under zero edge (`CHARTER.md` sections 2-3), on the martingale-outcome reading: inside each limit at its point estimate, which governs, the one-sided check beside it (E-221, the lead's O-5 ruling; the limits, budgets and weights the lead's, pinned before the survey), each baseline beaten on the composite pinned before the survey (or the pinned fallback, P under the bankroll stop) by the calibrated coin-seed test on the held-out years, one joint test of every firm's finalists (E-221, O-1) (a level bounding coin luck on that history; the history-level false-pass rate beside), the time leg a consistency condition, with the floors of CHARTER section 3.8; the trades' lift over the coin twin is no pass line; the verdict keeps 0 % denial, the placement off and the Focused Trader Program off; hand entry only stays |
| Part 1 and Part 6.2: "at least 5 minutes" | **amended in place (E-203):** at least L minutes, L = 5 the reference, 3 and 2 counted variants (E-202 (2)(c)) |
| Part 3, Part 5's worktree list and report, Part 6.2's test, 6.3 A, B and C, the power paragraph, "A candidate" | **amended in place (E-210):** judged on the journey under zero edge, not on a coin-twin lift; RL3 recast and F-02 and family B parked (E-208); each firm its own baselines; the data question asked before the first search pin |
| Part 5's steps 2, 3 and "Silence" | **amended in place (E-326, the operator's directive of 2026-12-01):** the escalation rule (above 48 wall-clock hours, 2 red-team BLOCK cycles, a major bottleneck: to the operator at once, with a short decision brief); the red team's BLOCK confined to five material classes, one review and one fix check |
| Part 5's "Briefs to workers" and "Silence" | **amended in place (E-333, the operator's directive of 2026-12-01):** the compute-first design gate (step 0): the multiplier arithmetic before any plan, declaration or build; above 48 wall-clock hours brute force, redesign the method (pilot-and-scale, striding, analytical bounds, batching) before drafting or escalating; escalate only a real trade-off left after the shortcuts are exhausted; infrastructure bottlenecks likewise |
| Part 3, 6.3 C, "A candidate" and the Part 3 row above | **amended in place (E-221, the lead's rulings by the operator's delegation):** inside each limit at its point estimate, which governs, the one-sided check beside it (the lead's O-5 ruling); the held-out years spent once by one joint fixed-sequence test of every firm's finalists (O-1); the limits, bankroll budgets, weights and size that matters the lead's, from H4's search-year results by a rule declared before H4 is read (O-3, Wave 4.2) |

| Part 5 (the loop, reporting, the queue) | **amended (E-384, the operator's master reset of 2026-12-09):** Part 7 below -- the survey shelved, commit speed P0, the infrastructure freeze, the queue holding only active rows, `ROADMAP.md` the only progress format, the circuit breakers |
---

## Part 1. Hard limits (never crossed, whatever a result suggests)

- **No payment, purchase, subscription, billing change or credit draw.** State the cost in `OPERATOR_SETUP.md` and
  move on.
- **No live orders, and no automated or API order entry design** -- the operator: it gets prop accounts banned.
  Every model is executed by hand with at least L minutes from alert to order (L = 5 the reference; 3 and 2 counted
  variants, E-202); resting orders may be published ahead.
- **No read of a confirmation window.** NQ from 2026-07-17 is reserved; it is not on disk, keep it that way. Declare a
  confirmation window per market before any development read.
- **No edit of anything vendored** (Stage 2's engine, stage one's propsim). Adapt in your own code.
- **No conduct-tier-1 design:** no hedging across accounts or firms, no simulator-fill exploitation or tight-bracket
  scalping, no maximum size into major news, no copying one trade across accounts, nothing that conceals a pattern.
- **No firm rule is used unless verified** on that firm's official help pages, with article id and date.
- **No result number typed into a document.** Numbers come from result files with manifests.
- **No result file deleted or overwritten.** A new reading is a new file under its own decision row.
- **The objective (Part 3) changes only with the operator.** Propose; do not adopt.

## Part 3. The objective (from the handoff, section 1; amended by the operator, E-008, E-207, E-210)

> **Amended 2026-12-07 (the operator, E-372).** Small predictive value counts: a trigger or feature that lifts the win
> rate at a given reward-to-risk is scored on the real path beside the zero-edge reading (its form declared and
> red-teamed in each family file), not only held by the no-harm floor. Build on answers on record (fix the dials
> already set; search only open ones). Latency is a manual-entry grace period (5, 3, 2 minutes; never below 2). One
> trade per account per day and no two positions at once are the operator's own rules; five accounts in all.

Find the way of running prop-firm accounts that gives a real user the best journey to making money: the least
bankroll, the fastest and cheapest path to a pass and a payout, a steady income, the lowest chance of going broke
first -- under zero edge (`CHARTER.md` section 3.2). Judged on the journey measures (`docs/MEASURES.md`) under the
limits (the lead's, set with the bankroll budgets and the weights from H4's search-year results by a rule declared
before H4 is read, pinned before the survey; E-221), against each baseline (naive coin, P-14, P-15, P-16, each under
the design's convention), on a composite score pinned with every other input before the survey (fallback P under the
bankroll stop, pinned instead, never after), by the calibrated coin-seed test on the held-out years, read once per
market by one joint fixed-sequence test of every finalist across the firms searched (E-221), with the time leg a
consistency condition (`CHARTER.md` sections 3.6-3.8). Report the frontier and a menu under the limits, never one
number. A floor, always: the zero-edge long-run gate (`CHARTER.md` section 3.8 (c)), so a design that helps users but
cannot grow is visible.

## Part 5. The loop (how the lead runs the work)

**Roles.** The lead works on `main` and writes no model code. It alone appends to `DECISIONS.md`, edits
`STATUS.md`, `TASK_QUEUE.md`, `PROGRESS.md`, merges branches and pushes. Workers propose decision rows as one finished
line with `D-NNN`; the lead numbers and commits them.

**Worktrees in use as memory allows** (E-340, G-6: agent workers follow E-320 (4)'s memory rule, within E-326's cap of two suite-running workers):
- `wt-verify` -- the research-structure track: the identities, the audit's fixes, stress checks, the engine.
- `wt-levels` -- signal sources and the mix: the trigger library by session, the naive coin, the component
  scheduler, the mix router and its no-opposing-positions guard (E-208).
- `wt-features` -- the lever map and the search: the lever-space sampler, the surrogate, the round proposer, the
  plateau check (E-208).
- `wt-firms` -- other firms' contracts: verification with `rules-verifier`, contract-fit reads with the solver.
- `wt-scout` -- read-only research and red-team reviews.
Create more as the queue needs; remove ones that finish.

**Each tick** (self-paced with `/loop`; wake on a finished job, or a fallback of 20-30 minutes):
1. **Collect:** read each worker's hand-back and each finished run's log; check `git diff` on its branch.
2. **Check before merging** (`merge-checklist`): its declaration row exists and came first; its tests pass with a
   time limit; no vendored file and no engine pin changed without a row naming it; no result file written outside a
   clean run; no figure typed; the identities hold; for a model, no feature reads a bar after the alert and splits
   are purged and embargoed. Then `auditor` on any result that matters, and `red-team` on any declaration before it
   is committed. The red team blocks only on five material classes (held-out or confirmation leakage; look-ahead;
   math, EV or false-pass errors; engine or rule identity drift; seed collisions or vendored tampering); everything
   else is a note; one review and one fix check (E-326).
3. **Diagnose failures** by the failure protocol; never rerun until it passes; at most 2 corrective cycles per item,
   then mark it `NEEDS_OPERATOR` in `STATUS.md` and tell the operator at once, in plain words, whether the defect is a
   real integrity or math bug or scope growth (E-326).
4. **Update** `STATUS.md`, `TASK_QUEUE.md`, `PROGRESS.md`; commit; push.
5. **Dispatch** (only steps of an approved plan: E-457, E-461) the next items within the limits: every idle worktree gets a queue item whose dependencies are met;
   at most one heavy run holds the run lock (`run.lock` at the repository root: the holder, the job, the start time,
   the expected end; a stale lock older than its expected end plus an hour is investigated, not stolen); light work
   runs in parallel. Put a watch on every heavy job (a stall, a failure line, the exit).

**Step 0, the compute-first design gate (E-333).** Before any plan, declaration or build is drafted or briefed, the
lead does the multiplier arithmetic (histories x arms x seeds x starts x sessions x the measured cost a unit). If the
brute-force version exceeds 48 wall-clock hours, it is not drafted and not escalated as "buy compute or shelve it": the
statistical or computational method is redesigned first (pilot-and-scale with a validated subset, start striding by the
effective sample size, analytical or exactness bounds, larger batches, a second machine) until it fits; only a real
trade-off left after the valid shortcuts are exhausted goes to the operator (E-326's brief). An infrastructure
bottleneck is treated the same way: a slow gate is a design bug to locate, not a fact to accept.

**Briefs to workers** are complete and self-contained: the goal, the decision row to read, the files to start from,
what is out of scope, the limits of Part 1, the hand-back format (commits, files, the identities and what they
compared, every interpretation made, timings and memory, proposed row text). A worker never runs a family or reads a
campaign result unless its brief says so.

**Silence.** No chat to the operator for routine progress; log to `PROGRESS.md`. Chat only for a result, a decision
the operator owns, or a blocker; and, unasked (E-326), before any compute budget is expanded or any task or chain
estimated above 48 wall-clock hours is begun (a short brief: the strict and the fast option, each one's wall-clock
cost, what changes statistically), and on any major compute or workflow bottleneck. **When the operator writes:** stop dispatching, give the progress report (the
scorecard against each baseline inside the limits, with the variant count; each search's round, its finalists, its held-out read ledger, and each design closed, carried or running with one line why;
what changed the picture; what the data cannot show; three to five next tasks), and wait.

## Part 6. Phase 1 -- the research tracks

### 6.1 What the handoff established (do not repeat)

Nine lever families and an account-size fit read are closed (handoff 3.1); rare calendar effects are dropped (too few
signals); OHLC rule searches against the coin twin found nothing that survives costs and latency (handoff 3.2).
Supply comes from a schedule (P-16's 5-minute marks); an edge is a side or a filter on those offers; a rare edge
belongs on the funded openings and a frequent one on every trade (the value map, handoff 2.7).

### 6.2 Labels and features (shared by every model family)

- **Label:** for each candidate alert time t, entry no earlier than t + L minutes (L = 5, or a counted 3 or 2, E-202; a market entry) or a resting order
  live from t + L that fills when the bar trades through its level (a limit needs a trade-through by one tick); the
  stop from the stop band; targets at each R; resolved by 15:10 CT as win, loss or flatten; a bar that could hit
  entry, stop and target is read stop-first. Stage 2's walks hold this for every 5-minute mark at market entry.
- **Features:** only from bars closed at or before t; normalised (rolling ATR, session spread, time-of-day medians),
  never raw price levels; a test that shifting the bars after t changes no feature (shift invariance).
- **The test:** a signal source is judged by what it adds to a design's journey under zero edge (`CHARTER.md`
  sections 3.2-3.8): its fills from the real orders, the path after each fill reflected with probability one half
  and each outcome redrawn at its bracket's driftless odds for the deciding reading, over paired seeds, its properties read -- supply, timing, resolution speed for a given shape, clustering, how
  differently timed it is from other components, hand-executability; supply and resolution gates before any outcome
  is read; nothing read on the held-out years outside a held-out test. The lift over the coin twin is no pass line
  (E-210).

### 6.3 The first families (each declared in its own row before it is built)

- **A. Resting-order levels, as triggers** (`wt-levels`): levels known before they trigger (prior day high/low,
  overnight high/low, opening-range high/low after it closes, frozen session-VWAP bands, round numbers, prior swing
  points); stop-entry for a break and limit for a pullback; the ticket published at least L minutes before it can
  trigger (L = 5 the reference; 3 and 2 counted variants, E-202); R values and an expiry as levers in the declared
  lever space; fill rate and adverse selection measured; judged under `CHARTER.md` section 3.2's zero edge (the path
  after the fill reflected with probability one half, and each outcome redrawn at its bracket's driftless odds for the
  deciding reading), the as-traded result beside as a stress; RL3 recast as an NY AM component, F-02 parked (E-208);
  one k per held-out test.
- **B. Feature library, then the lever map's surrogate** (`wt-features`): 30-50 normalised OHLCV features, kept as
  components for triggers' timing and resolution speed (`feature-rules` binds every source that reads bars); family
  B as a direction model is parked (E-208: Q-14, Q-95, Q-149; `features.py` and the B2 machinery kept); the
  machine learning is the surrogate over the lever space (`CHARTER.md` section 3.3) -- fitted on the search years'
  survey, proposing each round inside the limits, its method, rounds and seeds declared and every design it tries
  counted. Rules read off it afterwards (SHAP and the like) are exploratory and need their own declaration.
- **C. Other firms' contracts** (`wt-firms`): firms with end-of-day drawdown or no consistency rule, verified on their
  own pages; each firm its own execution protocol and its own baseline set, at least the naive coin on its own
  protocol (E-202); a solver-only contract-fit read first, described; a design search for the firm only under
  `CHARTER.md` section 3, its held-out years subject to their single use per market (section 3.6 (c): one joint test
  of every firm's finalists, held until each firm's search has finalists; E-221).
- **D. Structure** (`wt-verify`, continuous): the identities, the audit's fixes, the stress checks of D-663 on any
  candidate.

**Power:** six and a half years of NQ give low power for rare effects. More history (QuantConnect's free NQ/ES from
2009, which needs the operator's QuantConnect user ID and API token configured; or a Databento purchase of older bars,
stated not authorised) is a purchase or the operator's setup, and the operator held it (E-221): both stay in
`OPERATOR_SETUP.md`. The size that matters and the power are the lead's, set in Wave 4.2 with the power gate's result
(`CHARTER.md` section 3.7; E-221); a purchase is never asked for after a failure.

**A candidate** is a finalist of a declared search that passes `CHARTER.md` section 3.8 in its place in the finalist
sequence on the held-out years, on the martingale-outcome reading: inside each limit at its point estimate, which
governs, the one-sided check of crossing beside it (E-221, the lead's O-5 ruling), each baseline beaten on the pinned
composite by the calibrated coin-seed test at its k's level (the history-level false-pass rate beside), the time
leg's conditions met, the floors holding (the zero-edge gate, the fill and supply stress and the as-traded floors,
read on the real path (CHARTER 3.8), among them). It is then registered with the gatekeeper, audited, and waits for
confirmation data (a purchase: the operator's).

## Part 7. The operator's master reset (E-384, 2026-12-09)
**The operator's master reset (E-384, 2026-12-09), standing until the operator changes it:**
1. **F-13's 81-cell survey is shelved** (its rows closed). Kept: the benchmark re-run and the limits (Q-188e, Q-189),
   the eleven news calendars (E-383), the supply probe (Q-281). 2024-2026 stays sealed for the final combined
   family (F-14's triggers + rotation and sizing + per-phase R:R + the $1,000 daily loss limit); its grid spends no
   compute on low-dollar risk zones already known to underperform.
2. **Commit speed is P0** (Q-293): the records form gate; frozen-study tests moved to a path-triggered / full-run
   tier; no integrity, seed, reader, held-out or active-code test removed from every commit. Mac test parity
   (Q-266, Q-266c) halted; the Mac runs only heavy backtest partitions when needed.
3. **Infrastructure freeze** from Q-293's merge until real trigger results land: no new refactor, cleanup, tooling or
   helper item. All effort on: `run.lock` kept busy (Q-281, Q-188e, then Q-189); F-14 (build, calibration, screen);
   per-phase R:R (Q-203c) and the daily loss limit (Q-282).
4. **`TASK_QUEUE.md` holds only active critical-path rows** (done and shelved rows archived by
   `scripts/archive_queue.py`). Model routing (G-10): lead, red team, auditor and strategy math on the strongest model;
   mechanical helpers (test fixes, log watching, lookups, calibration plumbing) on a cheaper one.
5. **`ROADMAP.md` is the single progress board:** columns Milestone | Owner | State (DONE / CODING / REVIEW /
   BLOCKED BY X / QUEUED) | Remaining Gates. No percentages, no calendar dates for unbuilt code or reviews. Every
   progress update to the operator is `ROADMAP.md` verbatim plus what holds `run.lock`; no other format.
6. **Circuit breakers:** (a) no build or fix past 2 rounds and no item spawning more than 2 child items -- a third
   stops the thread and goes to the operator as a 3-line "simplify vs drop"; (b) the 72-hour result clock: 72 hours
   with no completed trading, baseline or probe reading (G-7) freezes every non-critical background task and the
   operator hears the single blocker; (c) the commit-speed alarm: a pre-commit run over 45 minutes, or a records-only
   commit over 10 minutes, is flagged at once as a blocking infrastructure bug.

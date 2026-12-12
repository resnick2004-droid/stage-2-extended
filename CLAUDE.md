# CLAUDE.md -- read this every session

Stage 2 Extended: execution models for a prop-firm **user's journey** (Topstep $50K first), built on Stage 2's engine,
vendored read-only. The charter is [`CHARTER.md`](CHARTER.md); the decision log [`DECISIONS.md`](DECISIONS.md)
(rows E-xxx; Stage 2's cited as "Stage 2 D-xxx"); the ranked queue [`TASK_QUEUE.md`](TASK_QUEUE.md); the live board
[`STATUS.md`](STATUS.md); the log [`PROGRESS.md`](PROGRESS.md); the lead's standing orders
[`DIRECTIVE.md`](DIRECTIVE.md). The brief this repository was started from is
`vendor/stage2/docs/HANDOFF_NEW_REPO_2026-11-15.md`, and the orchestration's is `docs/BOOTSTRAP_NEW_REPO_ORCHESTRATOR.md`
-- read on need. A new lead reads [`LEAD_ORIENTATION.md`](LEAD_ORIENTATION.md) first (E-340, G-9).

> **The operator's authority (Stage 2 D-452, carried):** anything that improves the research -- subagents, worktrees,
> tools, workflows -- is done without asking, **except a payment**: never authorise a purchase, subscription, billing
> change or credit draw; state the cost and wait. The operator does no work except setup and purchases;
> `docs/OPERATOR_SETUP.md` is the only channel for their manual tasks. A research question never goes to the operator:
> keep a safe default, record it under a decision row, report status. The operator is not a quant: every parameter is
> explained and classed fixed / searched / dropped. No automated or API order entry (it gets prop accounts banned).
>
> **The operator's standing rule (E-207):** "You can change anything at any point in our workflows that increases
> quality and increases efficiency of a task without sacrificing that quality." A change that weakens a safeguard is
> not covered; payments are never authorised.
>
> **The operator's escalation rule (E-326):** never expand a compute budget, or commit to any single task or
> prerequisite chain estimated above **48 wall-clock hours**, without first giving the operator a short decision brief
> (the strict and the fast option, the wall-clock cost of each, what changes statistically). A declaration or build
> that reaches **2 red-team BLOCK cycles** goes to the operator at once, with a plain summary: a real integrity or math
> bug, or scope growth. A major compute or workflow bottleneck is reported unasked (E-207).
>
> **The compute-first design gate, step 0 (E-333):** before drafting any plan, declaration or build, do the multiplier
> arithmetic (histories x arms x seeds x starts x sessions x measured cost a unit). If the brute-force version exceeds
> **48 wall-clock hours**, do not draft it and do not escalate "buy compute or shelve it": redesign the statistical or
> computational method first (pilot-and-scale, striding, analytical bounds, exactness arguments, batching) until it fits
> the machine; escalate only once the valid mathematical and engineering shortcuts are exhausted and a real trade-off
> remains. The same holds for infrastructure bottlenecks: a slow gate is a design bug to find (which shared helper or
> fixture couples the code tests to the records), not a fact to accept.

> **The operator's master reset (E-384, 2026-12-09), standing until the operator changes it:**
> 1. **F-13's 81-cell survey is shelved** (its rows closed). Kept: the benchmark re-run and the limits (Q-188e, Q-189),
>    the eleven news calendars (E-383), the supply probe (Q-281). 2024-2026 stays sealed for the final combined
>    family (F-14's triggers + rotation and sizing + per-phase R:R + the $1,000 daily loss limit); its grid spends no
>    compute on low-dollar risk zones already known to underperform.
> 2. **Commit speed is P0** (Q-293): the records form gate; frozen-study tests moved to a path-triggered / full-run
>    tier; no integrity, seed, reader, held-out or active-code test removed from every commit. Mac test parity
>    (Q-266, Q-266c) halted; the Mac runs only heavy backtest partitions when needed.
> 3. **Infrastructure freeze** from Q-293's merge until real trigger results land: no new refactor, cleanup, tooling or
>    helper item. All effort on: `run.lock` kept busy (Q-281, Q-188e, then Q-189); F-14 (build, calibration, screen);
>    per-phase R:R (Q-203c) and the daily loss limit (Q-282).
> 4. **`TASK_QUEUE.md` holds only active critical-path rows** (done and shelved rows archived by
>    `scripts/archive_queue.py`). Model routing (G-10): lead, red team, auditor and strategy math on the strongest model;
>    mechanical helpers (test fixes, log watching, lookups, calibration plumbing) on a cheaper one.
> 5. **`ROADMAP.md` is the single progress board:** columns Milestone | Owner | State (DONE / CODING / REVIEW /
>    BLOCKED BY X / QUEUED) | Remaining Gates. No percentages, no calendar dates for unbuilt code or reviews. Every
>    progress update to the operator is `ROADMAP.md` verbatim plus what holds `run.lock`; no other format.
> 6. **Circuit breakers:** (a) no build or fix past 2 rounds and no item spawning more than 2 child items -- a third
>    stops the thread and goes to the operator as a 3-line "simplify vs drop"; (b) the 72-hour result clock: 72 hours
>    with no completed trading, baseline or probe reading (G-7) freezes every non-critical background task and the
>    operator hears the single blocker; (c) the commit-speed alarm: a pre-commit run over 45 minutes, or a records-only
>    commit over 10 minutes, is flagged at once as a blocking infrastructure bug.

## The objective (CHARTER section 2)

> **Amended 2026-12-07 (the operator, E-372).** Small predictive value counts: a trigger or feature that lifts the win
> rate at a given reward-to-risk is scored on the real path beside the zero-edge reading (its form declared and
> red-teamed in each family file), not only held by the no-harm floor. Build on answers on record (fix the dials
> already set; search only open ones). Latency is a manual-entry grace period (5, 3, 2 minutes; never below 2). One
> trade per account per day and no two positions at once are the operator's own rules; five accounts in all.

**Judged on the user's journey (the operator, E-207, E-210; amending E-008):** a user's best journey to making money --
least bankroll, fastest, cheapest pass and payout, steady income, least ruin -- under zero edge (direction removed,
each outcome redrawn at its bracket's driftless odds; the coin is the evaluation's, not the playbook's: each design's
side comes from its own trigger under the no-harm floor, accounts alternate, and no two of the user's accounts or firms
hold opposite positions at once, E-221). A design passes only if it sits inside each limit at its point estimate,
which governs, the one-sided check beside it (E-221, the lead's O-5 ruling); beats each baseline (naive
coin, P-14, P-15, P-16, same convention) on the composite pinned before the survey (fallback: P under the bankroll
stop; the limits, budgets and weights the lead's, from H4's search-year results by a rule declared before H4 is read,
E-221) by the calibrated coin-seed test at 0.05 / (k (k+1)) on the held-out years, read once, by one joint test of
every firm's finalists (E-221) -- bounding coin luck on that history, not a lucky history (the history null's rate
beside); and holds the floors. Verdict: 0 % payout denial, placement off,
Focused Trader Program off; measures: `docs/MEASURES.md`. One k per held-out test: k = 10 spent (F-01, E-007), 11
unspent (F-02, E-094, E-095), 12 spent (F-03, E-192); next 13.

## Rules that have teeth

- **`vendor/` is read-only** (E-002). A hook denies edits under it; `tests/test_vendor_integrity.py` checks every byte
  against `vendor/MANIFEST_stage2.sha256`. Import the engine; write adapters in this repository's own package. A newer
  Stage 2 is a new snapshot under a new decision row. The bars and atlas are licensed: copied uncommitted by
  `python scripts/vendor_stage2.py --data`, never committed, never shown in a screenshot on OneDrive.
- **Identities first, refusing.** `identity/stage2_identity.py` must hold (P-14 and P-16 reproduced path for path)
  before any result of this repository is believed. Every new runner has its own identity against Stage 2's files.
- **Declare the family before building it.** A family file under `prereg/F-xx_*.md`, pinned by sha256 in its decision
  row (`tests/test_declarations_fixed.py`); nothing declared is edited -- a change is a new family. Only a carried
  candidate takes a registration id. Count every cell.
- **Results.** Written only with a sidecar manifest (Stage 2's `propedge.reporting.results.write_result`, imported
  from the vendored tree, or this repository's equivalent); run once from a clean checkout of a named commit; one heavy
  run at a time on the machine, watched to its end. **No result number is typed into a document**: it is computed from
  a result file; a number that cannot be traced is deleted.
- **The failure protocol.** A failed check stays on record; diagnose (terminal states -> stage decomposition ->
  component in isolation -> replication with seeds fixed beforehand); never rerun until it passes.
- **Windows.** Development NQ 2020-01-02 to 2026-07-16 only. NQ from 2026-07-17 is the declared confirmation window,
  never read until a carried candidate is registered, and it is a purchase.
- **Firm rules** come only from Stage 2's verified ledger (`vendor/stage2/config/rules.yaml`); a rule not in it is
  verified on the firm's official help centre (article id and date) under a decision row before it is loaded.
- **Conduct** (Stage 2 D-145): tier 1 hard (no hedging across accounts or firms, no simulator-fill exploitation, no
  maximum size into major news, nothing that conceals a pattern); tier 2 modelled, off in the base case (D-289);
  tier 3 priced (0 % denial in the verdict).

## The orchestration (DIRECTIVE.md; E-005)

- **One lead, on `master`.** It writes no model code. It alone appends to `DECISIONS.md`, edits `STATUS.md`,
  `TASK_QUEUE.md` and `PROGRESS.md`, merges branches and pushes (the single-writer rule). A worker proposes a decision
  row as one finished line `| E-NNN | ... |`; the lead numbers and commits it.
- **Workers in worktrees** under `%LOCALAPPDATA%\stage2-extended-wt\<name>` (branch `wt/<name>`, made by
  `git worktree add`, never under OneDrive, never Claude Code's `.claude/worktrees`): wt-verify (identities, audit
  fixes, stress checks, the engine), wt-levels (family A), wt-features (feature library, family B), wt-firms (other
  firms' contracts), wt-scout (read-only research and red-team reviews). A worker builds one declared item, tests it,
  commits on its branch, never merges, never writes the decision log (skill `worker-protocol`).
- **Light and heavy.** Light: reading, code, unit tests on synthetic data with a time limit, small checks -- many at
  once. Heavy: anything that reads the full bars, a solve, a campaign, the engine beyond a few paths -- **one at a time
  on the machine, under `run.lock`** at the repository root (git-ignored; holder, job, start, expected end; a lock
  older than its expected end plus an hour is investigated, never stolen; skill `run-lock`). Every heavy job is
  watched to its exit. Threads: `OMP_NUM_THREADS` at most 2. A heavy job whose peak memory a worker is measured runs
  up to min(cores - 2, (free memory - 2 GB) / that peak) workers (E-320 (4), E-326); an unmeasured job at most 2; a
  pinned declaration's own worker count where it states one. At most 2 agent workers that run test suites at once,
  plus light drafters that run only their own files' tests (E-326).
- **Merging** follows the skill `merge-checklist`: the declaration came first, tests pass with a time limit, nothing
  vendored changed, no result written outside a clean run, no typed figure, the identities hold, no feature reads a
  bar after its alert. `auditor` on any result that matters; `red-team` on any declaration before it is pinned. The
  red team blocks only on five material classes -- held-out or confirmation leakage; look-ahead; math, EV or
  false-pass errors; engine or rule identity drift; seed collisions or vendored tampering -- everything else is a note;
  one review and one fix check (E-326).
- **Silence.** Routine progress goes to `PROGRESS.md`. The operator hears only a result, a decision that is theirs,
  a blocker, or an escalation under E-326 (above 48 hours, 2 BLOCK cycles, a major bottleneck). When the operator writes: stop dispatching, give the progress report (DIRECTIVE Part 5), wait.

## Machine facts

- Windows 11, 16 GB, the repository on OneDrive (which locks files under a running job: runs and worktrees live in
  `%LOCALAPPDATA%`). Memory decides concurrency: a Stage 2 family run peaked near 3 GB.
- **The licensed data:** this tree's `vendor/stage2/data/bars` and `data/atlas` are the one copy (E-002); every
  worktree and clean checkout links them as **directory junctions** (`mklink /J`), read in place, never copied again,
  never written. Remove a worktree by unlinking its junctions first, never through them.
- **Clean runs** come from a detached checkout of a committed commit under `%LOCALAPPDATA%\stage2-extended-runs\`,
  junctions linked, `git status` empty before the command, the log beside the checkout (`scripts/run_clean.py`).
- **Git hooks:** pre-commit runs vendor integrity and the fast test tier; post-commit pushes to `origin` (public on purpose, for an outside audit: E-406)
  in the background (`python scripts/install_hooks.py` installs both).

## Practical notes

- Python 3.12. `python -m pytest -q` (the identity test takes about a minute). `python scripts/vendor_stage2.py
  --verify` checks the snapshot and the data.
- The vendored code puts `vendor/stage2` and `vendor/stage2/scripts` on `sys.path`; run anything that imports it in
  its own process (as `tests/test_stage2_identity.py` does). One BLAS thread per process.
- Windows shell: no inline `python -c` with backticks; background long jobs and watch them; never `find /`.
- Every function that draws randomness takes an explicit seed; seeds are fixed in the family file before the run.

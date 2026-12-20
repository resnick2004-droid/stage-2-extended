# CLAUDE.md -- read this every session

Stage 2 Extended: the home of the prop-firm **user's journey** research and its confirmation engine (E-455, E-457),
built on Stage 2's engine, vendored read-only. **Read [`ROADMAP.md`](ROADMAP.md) first**: the goal, the three stages,
every milestone's state and what waits on the operator. The charter is [`CHARTER.md`](CHARTER.md); the decision log
[`DECISIONS.md`](DECISIONS.md) (rows E-xxx; Stage 2's cited as "Stage 2 D-xxx"); the operator's words
[`docs/OPERATOR_COMMENTS.md`](docs/OPERATOR_COMMENTS.md); the queue [`TASK_QUEUE.md`](TASK_QUEUE.md); the log
[`PROGRESS.md`](PROGRESS.md). How the lead, workers, worktrees and reviews run: [`docs/ORCHESTRATION.md`](docs/ORCHESTRATION.md)
(with `DIRECTIVE.md` and `LEAD_ORIENTATION.md`), read on need.

## The goal and the three stages (ROADMAP.md's top block)

The most profitable way to trade prop-firm accounts: the best journey for a real user to making money, from the
firms' contract shape measured with zero edge assumed; then whether real entry triggers add profit (small predictive
value counts, E-372); across several firms, each on its own verified rules (E-202); confirmed once on the sealed
2024-2026 years, then piloted by hand. The operator's map (E-372): **Stage 1** parameters (coin-flip baselines; per firm:
risk, reward-to-risk per phase, account settings) -> **Stage 2** execution model (triggers scored against those
baselines; the main line) -> **Stage 3** confirmation, final exam and pilot. Per-firm baselines are explored in
`C:\Users\resni\prop-fastlane`; this repository confirms finalists; Campaign Studio (2C) displays runs and finds nothing.

## Working with the operator

- **Approve before new tasks (E-457):** propose, then act. No new task, test, run or family starts, and nothing is
  deleted or moved, without the operator's yes; finishing an approved task's own steps is fine. Nothing is scrapped
  before its content is migrated.
- **Record as you go (E-457):** every rule, decision or preference the operator states goes into
  `docs/OPERATOR_COMMENTS.md` (and memory if standing) before the reply; every finished step updates `ROADMAP.md` in
  the same commit. If the board and reality disagree, fix the board first.
- **Progress updates** are `ROADMAP.md` verbatim plus what holds `run.lock` (E-384 (5)); the board's columns are fixed
  (Milestone | Owner | State | Remaining Gates), with no percentages and no dates for unbuilt work.
- **Write for the operator:** plain and short (problem / fix / what to look at). P is the share of simulated users
  ahead in cash, never a payout chance; a "pick" is only the objective winner of a declared test; each limit names its
  origin (the firm, the operator, or our own safeguard).

> **The operator's authority (Stage 2 D-452, carried):** anything that improves the research -- subagents, worktrees,
> tools, workflows -- is done without asking, **except a payment**: never authorise a purchase, subscription, billing
> change or credit draw; state the cost and wait. The operator does no work except setup and purchases;
> `docs/OPERATOR_SETUP.md` is the only channel for their manual tasks. The operator is not a quant: every parameter is
> explained and classed fixed / searched / dropped. No automated or API order entry (it gets prop accounts banned).
> Since E-457, "without asking" covers only quality and efficiency fixes inside an approved task (E-207); a change that
> weakens a safeguard is never covered.
>
> **The escalation rule (E-326):** never expand a compute budget, or commit to any single task or prerequisite chain
> estimated above **48 wall-clock hours**, without first giving the operator a short decision brief (the strict and the
> fast option, the wall-clock cost of each, what changes statistically). A declaration or build that reaches **2
> red-team BLOCK cycles** goes to the operator at once. A major compute or workflow bottleneck is reported unasked.
>
> **The compute-first gate, step 0 (E-333):** before drafting any plan, declaration or build, do the multiplier
> arithmetic (histories x arms x seeds x starts x sessions x measured cost a unit). Above **48 wall-clock hours**,
> redesign the method first (pilot-and-scale, striding, analytical bounds, exactness arguments, batching); escalate only
> once the valid shortcuts are exhausted. A slow gate is a design bug to find, not a fact to accept.
>
> **Circuit breakers (E-384 (6)):** (a) no build or fix past 2 rounds and no item spawning more than 2 child items -- a
> third stops the thread and goes to the operator as a 3-line "simplify vs drop"; (b) 72 hours with no completed
> trading, baseline or probe reading freezes every non-critical background task and the operator hears the single
> blocker; (c) a pre-commit run over 45 minutes, or a records-only commit over 10 minutes, is flagged at once.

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

## The orchestration, in short (detail: docs/ORCHESTRATION.md)

- **One lead, on `master`**, the single writer of `DECISIONS.md`, `STATUS.md`, `TASK_QUEUE.md`, `PROGRESS.md` and
  `ROADMAP.md`; it merges and pushes. Workers build one declared item each in worktrees under
  `%LOCALAPPDATA%\stage2-extended-wt\<name>` (never under OneDrive), commit on their branch, never merge.
- **Heavy work one at a time under `run.lock`** (skill `run-lock`), watched to its exit; `OMP_NUM_THREADS` at most 2.
- **Merging** follows the skill `merge-checklist`; `auditor` on any result that matters; `red-team` on any declaration
  before it is pinned (blocking only on the five material classes, E-326).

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

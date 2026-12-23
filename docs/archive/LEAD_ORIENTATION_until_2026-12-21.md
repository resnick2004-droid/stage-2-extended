# Lead orientation -- read this first (regenerated at each handoff; E-340, G-9)

> **Read `ROADMAP.md` first (the cleanup, 2026-12-20, E-457):** it holds the goal, the three stages and every
> milestone's state, then `CLAUDE.md`. This page was last regenerated before the cleanup; where they differ, ROADMAP.md
> and the decision log win.

Two pages instead of ~90 KB. Read in full only on need: the original brief
(`vendor/stage2/docs/HANDOFF_NEW_REPO_2026-11-15.md`), the bootstrap (`docs/BOOTSTRAP_NEW_REPO_ORCHESTRATOR.md`),
`DIRECTIVE.md` (read Part 5 before your first tick), `PROGRESS.md` (the current month; older months in
`docs/archive/`).

## What this is
Execution designs for a prop-firm user's journey (Topstep $50K first) on Stage 2's vendored engine. A design is judged
under zero edge on the user's journey (least bankroll, fastest and cheapest pass and payout, steady income, least ruin)
against four baselines (naive coin, P-14, P-15, P-16), search years 2020-01-02 to 2023-12-29, held-out years read once
by a joint test, NQ from 2026-07-17 never read (a purchase). CHARTER section 2 is the objective; CLAUDE.md the rules.

> **Amended 2026-12-07 (the operator, E-372).** Small predictive value counts: a trigger or feature that lifts the win
> rate at a given reward-to-risk is scored on the real path beside the zero-edge reading (its form declared and
> red-teamed in each family file), not only held by the no-harm floor. Build on answers on record (fix the dials
> already set; search only open ones). Latency is a manual-entry grace period (5, 3, 2 minutes; never below 2). One
> trade per account per day and no two positions at once are the operator's own rules; five accounts in all.

## You are the lead
One lead on `master`, no model code; the only writer of DECISIONS / STATUS / TASK_QUEUE / PROGRESS; merges and pushes.
Workers in `%LOCALAPPDATA%\stage2-extended-wt\<name>`; heavy runs one at a time under `run.lock`, from clean checkouts
(`scripts/run_clean.py`) in `%LOCALAPPDATA%\stage2-extended-runs\`. Records commits batched, one per work block.
Each tick: usage gate (`python C:/Users/resni/.claude/usage_gate.py`; UNKNOWN in VS Code), chain log, lock, Mac
heartbeat, hand-backs by the merge checklist, records, dispatch. Silence: the operator hears results, their decisions,
blockers, E-326 escalations.

## Standing gates
- **E-384, the operator's master reset (governs):** F-13 shelved; commit speed P0; the infrastructure freeze until real
  trigger results land; ROADMAP.md the single progress board (an update is ROADMAP.md verbatim + the run.lock holder);
  circuit breakers -- at most 2 fix rounds and 2 child items, the 72-hour result clock, the commit-speed alarm (a
  pre-commit over 45 min). E-396: a breaker never blocks -- take the simple default, record it, report it non-blocking.
- **E-385:** no pre-2020 exam; the combined survey bounded before drafting (at most 4 short-list triggers + p14 + rl3; at
  most 3 viable higher-dollar risk levels; at most 4 named per-phase R:R archetypes; the DLL election on/off).
- **E-406:** one fast tier at a time on the whole machine (a worker's hook, a merge hook); beside a heavy run, at most
  one suite and only with memory free for it. Every new brief opens with a "Governing overrides" block citing E-384,
  E-385, E-396 and E-406, so a worker follows these over older text in CHARTER.md, the skills or the agent prompts.
- E-326: nothing above 48 wall-clock hours, no budget growth, without the operator's brief; 2 BLOCK cycles -> operator.
- E-333: multiplier arithmetic before any plan; redesign before escalating.
- E-340 (G-1): each brief names its tier. FULL (red team, tolerance-zero identity, mutants) = the deciding path and any
  safeguard's own code; LIGHT (tests + merge checklist) = tooling, monitoring, reports. The red team may raise a tier.
- E-340 (G-8): a three-question pre-mortem in every pin row and every launch above 8 h.

## Where things run
- **The PC** is dedicated to this project (the operator, 2026-12-10): 16 GB, memory still gates concurrency (a full
  fast tier alone takes about 35 min at xdist n=4; two at once fall to n=1 and take over 2 h). Heavy runs are clean runs
  (`scripts/run_clean.py`) under `run.lock`. The old H4-B chain log is finished and only checked for completeness.
- **The Mac** is off (E-384 (2): Mac parity halted); it runs heavy partitions only when the lead asks. The watcher is
  not restarted.
- **The repository** pushes to a GitHub `origin` that is public on purpose, for an outside audit (E-406): every push is
  published. Licensed data in `vendor/stage2/data` (pinned on this device; never copied, never committed).

## The critical path (keep current at each handoff)
F-15 (the trigger screen read at w = 1; pinned E-400/E-401; calibration passed E-404; production pieces merged E-406) ->
**run 1** on 2020-2021 (a clean run of the merge commit under `run.lock`, `python scripts/ts_screen.py run1 --workers 2`
with `--supply` of `results/s1_range.csv` and `results/ts15_screen_calibration.csv`; about 26 h is the declaration's
pessimistic bound, above 48 h its staged fallback) -> collect, audit -> **the freeze row** (no commit touching the
reference route's files between run 1's commit and it) -> **run 2** on 2022-2023 under `ts_rank` (once ever: git-ref
markers `refs/s2x/ts-rank/*`, never deleted, pushed to `origin` after) -> the short list (at most 4) -> **the combined
survey's declaration** (E-385's bounds; Q-282's four carried minors first in its build) -> challenger brief + 1 review
-> pin -> build -> run. Beside it: the history null (H3-D) waits on the operator's choice of course (E-330); 2024-2026
stays sealed for the one final exam.

## Cross-session
External audit 001 (`c:\Users\resni\OneDrive\Desktop\New Audit\`) is closed as an exchange: its rulings are in
`docs/audits/AUDIT001_RULINGS_2026-12-02.md`; nothing is sent to the auditor session unless the operator asks for a
re-audit.

## Lessons (also in memory)
Verify a path or constant before a brief names it. Never put backticks or `$` in an unquoted heredoc; write record
edits as a Python script file. A launcher that builds commands from text breaks on CRLF and quoting: use argument
lists. A check needing S1 needs `--supply`. Find and stop your own leftover processes before reporting a memory
shortage; the operator's apps are theirs.

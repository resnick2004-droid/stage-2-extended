# Lead orientation -- read this first (regenerated at each handoff; E-340, G-9)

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
- E-326: nothing above 48 wall-clock hours, no budget growth, without the operator's brief; 2 BLOCK cycles -> operator.
- E-333: multiplier arithmetic before any plan; redesign before escalating.
- E-340 (G-1): each brief names its tier. FULL (red team, tolerance-zero identity, mutants) = the deciding path and any
  safeguard's own code; LIGHT (tests + merge checklist) = tooling, monitoring, reports. The red team may raise a tier.
- E-340 (G-8): a three-question pre-mortem in every pin row and every launch above 8 h.

## Where things run
- **PC chain:** the lead's chain under `%LOCALAPPDATA%\stage2-extended-lead\scripts\` (moving to `scripts/` by Q-245);
  log `%LOCALAPPDATA%\stage2-extended-runs\h4b-pc-chain.log`. It waits for free memory and the lock.
- **The Mac:** `scripts/mac_agent.py` under launchd; work list `config/mac_assignments.json` (lead-edited, on
  master); heartbeat on branch `mac/status`; results on `mac/<run>`; watcher `python scripts/mac_watch.py --loop` on the
  PC wakes the lead on events only. A failure blocks it until listed in `failures_acknowledged`.
- **Machine:** 16 GB; the operator's desktop apps often hold most of it -- memory gates the heavy runs. Licensed data
  in `vendor/stage2/data` (pinned on this device; never copied, never committed).

## The critical path (keep current at each handoff)
H4-B's remaining parts (PC: P-16 parts 4-7, then F-13's two remaining identity checks; Mac: P-16 parts 1-3; the
Mac's held parts pushed once Q-243 merges) ->
Q-243 (the guard reads H4-B's schema) -> H4-B collected, Q-188b closed -> Q-189 (W42-R2 sets limits and delta*) ->
H3-D right-sized (Q-248) and its rules pinned -> F-13's fixes (Q-246, Q-247: plateau, realised-risk rule, pilot and
measured T, multiprocessing, checkpoint/resume) -> F-13's red-team read and pin -> F-13's first coarse screen.

## Cross-session
External audit 001 (`c:\Users\resni\OneDrive\Desktop\New Audit\`) is closed as an exchange: its rulings are in
`docs/audits/AUDIT001_RULINGS_2026-12-02.md`; nothing is sent to the auditor session unless the operator asks for a
re-audit.

## Lessons (also in memory)
Verify a path or constant before a brief names it. Never put backticks or `$` in an unquoted heredoc; write record
edits as a Python script file. A launcher that builds commands from text breaks on CRLF and quoting: use argument
lists. A check needing S1 needs `--supply`. Find and stop your own leftover processes before reporting a memory
shortage; the operator's apps are theirs.

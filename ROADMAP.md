# ROADMAP -- the single progress board (the operator's master reset, E-384)

Fixed columns; no percentages, no calendar dates. States: DONE / CODING / REVIEW / BLOCKED BY X / QUEUED. Remaining
gates are the exact steps left, with a run's time only where it is measured or declared. The lead updates this file in
the same commit as the change it reports; every progress update is this file verbatim plus what holds `run.lock`.

**This repository is the confirmation engine (E-455):** exploration runs outside it, in `C:\Users\resni\prop-fastlane`; only shortlisted finalists come here -- a confirmation on the search years with the trusted engine, the history null, then the one final exam on 2024-2026.

## Stage 1 -- Baselines, limits and the supply probe

| Milestone | Owner | State | Remaining Gates |
|---|---|---|---|
| News-day release calendars, 2020-2023 (11 publishers; ISM and early Conference Board by the conservative block) | lead | DONE | -- |
| Supply probe: how often five accounts at one position and one trade a day sit idle | lead (PC) | DONE (E-386; exploratory, deciding nothing; an input to the combined survey) | -- |
| Benchmark re-run remainder: the coin's and P-16's classification, the check, the last part, four audits | lead (PC) | DONE (E-393: the deciding readings audited clean; two side readings defective and not cited, your 'simplify') | -- |
| Limits, budgets and weights applied from the benchmarks | lead | DONE (E-397: applied once, audited clean, pinned; caveats printed beside every limit) | -- |

## Stage 2 -- Execution model: triggers, per-phase R:R, the daily loss limit, the combined survey

| Milestone | Owner | State | Remaining Gates |
|---|---|---|---|
| Trigger screen design (6 new trigger types + p14 + rl3; 372 variants) | lead | DONE (locked) | -- |
| Trigger screen build | worker (wt-features) | DONE (E-390: the red team's fix check passed; merged) | -- |
| Trigger screen news windows: the 2 series section 5 names with no calendar yet (pending home sales; EIA natural gas storage) | lead | DONE (E-387: no free official dates exist; both series blocked conservatively, built with the reader purposes) | -- |
| Trigger screen's reader purposes (released by E-397; built with the 1:1 screen's build round) | worker (wt-features) | DONE (E-406: merged after one BLOCK and two fix rounds) | -- |
| Trigger screen calibration on synthetic data (W1-W4) | lead (PC) | DONE (E-404: passed; audited, holds with caveats) | -- |
| Trigger screen run on 2020-2023 | lead (PC) | DONE (E-409: run 2 read once and audited; the one carried setting lost on 2022-2023, so the short list is empty and no new trigger goes on) | -- |
| Per-phase reward-to-risk (a w for the evaluation, the funded first trade, the funded rest) | worker (wt-levels) | DONE (E-402: merged; five minor fixes carried into the loss-limit build) | -- |
| The $1,000 daily loss limit election modelled | worker (wt-levels) | DONE (E-405: merged; four latent minor fixes carried into the combined survey's build) | -- |
| Combined survey, bounded before drafting (E-385): triggers = the short list (at most 4) + p14 + rl3; risk per trade only at viable higher-$ levels (at most 3); per-phase R:R as at most 4 named archetypes, never a full cross of the three phases; daily loss limit on/off; rotation and sizing at most 2 settings; staged pruning (stage 1 each trigger at a central setting, the best 2 kept; stage 2 those crossed with the archetypes, risk levels and loss limit); the cell count computed under E-333 before drafting | lead + worker (wt-features) | BLOCKED BY your pause (E-453; was CODING: E-416, E-417 build merged, E-420 fixes merged) | the fixes merged (E-420; the B-I identities held) -> 1 review -> gatekeeper -> pin (F-16) -> your review of the new checkpoint exports (Q-298) -> pre-gate baseline reading -> go row -> run -> family power gate declared after the finalists |
| Fill-in measurements before the dial (Q-300; the look-back review): days stood aside by reason and session at the survey's stops; funded-opening dollars against P-16's; the supply probe re-run at the survey's real conditions (its stops, news rule, every w, each dial setting); the cost arithmetic at 96 and 144 designs and one measured per-stage design; the pre-gate baseline reading early if it can run before the pin | lead + worker (wt-features) | DONE (E-419) | -- |
| Stop-width dial (Q-301; your choice B): the stop's width searched at two settings, the second's direction (tighter or wider) set from Q-300's numbers | lead + worker | DONE (E-419: the wider setting chosen from Q-300's numbers; the survey's run time computed under 48 hours, so no options needed) | checked in the survey's one review |
| Run-readiness fixes (Q-299; the readiness review): two workers with save-and-resume so a crash cannot spend the survey's one run; the run marker moved to just before the first design; the end-of-run build tested first; readings saved on failure; memory watched during the run | worker (wt-levels) | DONE (E-420: merged; one minor fix parked under the freeze) | -- |
| Your checkpoint design and Campaign Studio export (Q-298): one design run alone (exploratory, deciding nothing), its journeys and a per-signal outcome table at each reward-to-risk with exit times; nothing else runs until you have reviewed it | worker + lead | BLOCKED BY your pause (E-453; the v1c exports built, their audit FAILs the audit's own misreading, E-452; was CODING: E-422: your 23 fixes approved; E-428: export, audit and Studio fixes merged; E-431: the state solve built, its identity against Stage 2 holding; E-433: engine fixes merged, paired with the baselines; E-435: the state solve reads the regime scale; E-436: the export and its audit under the regime scale) | the state tables solved (E-441), the export under them built (E-443), the first exports' stuck funded accounts fixed and the tables re-solved (E-444, E-446, E-447; the $25-grid and K = 12 checks failed, E-442, E-445), the second exports' stuck seats closed and the tables re-solved (E-448, E-449, E-451) -> the two exports, audited, Studio checked field by field -> your review -> the re-solve at the $25 grid and K = 12 with the cost fix (E-442, E-445) before the family declaration |
| Next family, after the survey (Q-302, Q-303): why each idle account is idle (busy, no signal, news, out of room, already traded); then, if blocking is a real cause, same-direction overlap and no 5-minute gap as levers (never opposite positions; the joint redraw defined first); late sessions only for stages whose target finishes in time; a below-1:1 evaluation set (parked); scored on time to first payout, executions per day and fees per payout (added to the measures first) | lead + worker | BLOCKED BY your pause (E-453; was QUEUED after the survey) | measures amended -> declaration -> 1 review -> pin -> run |

## Stage 3 -- Final exam and pilot

| Milestone | Owner | State | Remaining Gates |
|---|---|---|---|
| History null (H3-D): how often a design passes by a lucky history; must run before any reading of 2024-2026 (E-375 (2)(b)) | operator decision, then lead | BLOCKED BY the operator's choice of its course (E-330: the trimmed design did not fit the machine) | operator's choice -> declaration -> 1 review -> run |
| Final exam: the combined survey's finalists, once, on 2024-2026 (sealed until then; the only deciding test) | lead | BLOCKED BY the combined survey, its family power gate (E-412) and the history null | declaration -> 1 review -> pin -> one read -> audit |
| Pilot (manual entry, never automated orders) | operator + lead | BLOCKED BY a pass in the final exam | pilot plan -> operator's go |

## Infrastructure (P0; then the freeze)

| Milestone | Owner | State | Remaining Gates |
|---|---|---|---|
| Commit-speed fix: records form gate, frozen-study tests to a path-triggered tier, parallel test measurement | worker (wt-verify) | DONE (E-399: merged, hooks reinstalled) | measured times recorded at the next records commit |
| Commit-speed alarm: hooks over 2 hours under three workers on about 2 GB free; a live hook's lock taken over at 2 hours (Q-308) | worker (wt-verify) | DONE (E-432: the lock's holder heartbeats; the merge's slow tier path-triggered, E-428) | hooks staggered by the lead until memory allows two at once |
| After it: the infrastructure freeze (no new tooling, cleanup or refactor item until real trigger results land) | lead | DONE (in force from E-399) | ends when real trigger results land; lifted for the project cleanup only (E-457) |
| Project cleanup around the goal (docs/cleanup_2026-12-20/HANDOFF.md section 4; E-457) | lead | CODING | step 1 DONE (E-457; docs/OPERATOR_COMMENTS.md) -> 2 ROADMAP.md rebuilt as the goal tree -> 3 CLAUDE.md cut -> 4 TASK_QUEUE.md archived -> 5 memory -> 6 global config -> 7 the reminder hook -> 8 worktrees and old folders -> 9 prop-fastlane -> 11 the suite and the report; each area on your yes |
| Your setup for the long run (docs/OPERATOR_SETUP.md): Windows Update restarts paused, the PC plugged in and never sleeping, memory-heavy apps closed | operator | QUEUED (before the go row) | the steps written -> you do them -> confirmed |

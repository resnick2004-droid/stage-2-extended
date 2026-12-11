# ROADMAP -- the single progress board (the operator's master reset, E-384)

Fixed columns; no percentages, no calendar dates. States: DONE / CODING / REVIEW / BLOCKED BY X / QUEUED. Remaining
gates are the exact steps left, with a run's time only where it is measured or declared. The lead updates this file in
the same commit as the change it reports; every progress update is this file verbatim plus what holds `run.lock`.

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
| Trigger screen's reader purposes (released by E-397; built with the 1:1 screen's build round) | worker (wt-features) | QUEUED (next on wt-features, with the 1:1 build's four minor fixes and four reporting items) | build -> 1 review -> merge |
| Trigger screen calibration on synthetic data (W1-W3) | lead (PC) | CODING (E-403: the 1:1 build merged; the calibration clean run holds run.lock) | calibration run (bound 3.3 h at 2 workers, the builder's tiny-run timing) -> collect -> audit -> record |
| Trigger screen run on 2020-2023 | lead (PC) | BLOCKED BY the calibration and the reader purposes | run 1 on 2020-2021 (timed first; ~26 h at 2 workers is the declaration's pessimistic bound; above 48 h the declared staged fallback runs) -> freeze row -> run 2 on 2022-2023 (under 1 h, declared) -> short list, which goes straight into the combined survey as an input (no pre-2020 exam, E-385) |
| Per-phase reward-to-risk (a w for the evaluation, the funded first trade, the funded rest) | worker (wt-levels) | DONE (E-402: merged; five minor fixes carried into the loss-limit build) | -- |
| The $1,000 daily loss limit election modelled | worker (wt-levels) | CODING (E-403) | per-phase R:R's five minor fixes + build -> 1 review -> merge |
| Combined survey, bounded before drafting (E-385): triggers = the short list (at most 4) + p14 + rl3; risk per trade only at viable higher-$ levels (at most 3); per-phase R:R as at most 4 named archetypes, never a full cross of the three phases; daily loss limit on/off; rotation and sizing at most 2 settings; staged pruning (stage 1 each trigger at a central setting, the best 2 kept; stage 2 those crossed with the archetypes, risk levels and loss limit); the cell count computed under E-333 before drafting | lead | BLOCKED BY the short list, per-phase R:R, the loss limit, the limits applied | declaration -> challenger brief + 1 review -> pin -> build -> 1 review -> run |

## Stage 3 -- Final exam and pilot

| Milestone | Owner | State | Remaining Gates |
|---|---|---|---|
| History null (H3-D): how often a design passes by a lucky history; must run before any reading of 2024-2026 (E-375 (2)(b)) | operator decision, then lead | BLOCKED BY the operator's choice of its course (E-330: the trimmed design did not fit the machine) | operator's choice -> declaration -> 1 review -> run |
| Final exam: the combined survey's finalists, once, on 2024-2026 (sealed until then; the only deciding test) | lead | BLOCKED BY the combined survey and the history null | declaration -> 1 review -> pin -> one read -> audit |
| Pilot (manual entry, never automated orders) | operator + lead | BLOCKED BY a pass in the final exam | pilot plan -> operator's go |

## Infrastructure (P0; then the freeze)

| Milestone | Owner | State | Remaining Gates |
|---|---|---|---|
| Commit-speed fix: records form gate, frozen-study tests to a path-triggered tier, parallel test measurement | worker (wt-verify) | DONE (E-399: merged, hooks reinstalled) | measured times recorded at the next records commit |
| After it: the infrastructure freeze (no new tooling, cleanup or refactor item until real trigger results land) | lead | DONE (in force from E-399) | ends when real trigger results land |

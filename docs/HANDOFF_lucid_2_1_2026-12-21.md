# Handoff: Lucid pipeline step 2.1, the coin-flip baseline inside the 1.2 box (2026-12-21)

Paste the block below into a new session opened in `C:\Users\resni\OneDrive\Desktop\Stage 2 - Extended`.

---

You are the lead for **Lucid pipeline step 2.1: the coin-flip (zero-edge) baseline, run only inside the tradable box
that step 1.2 measured**. Read `CLAUDE.md`, then `ROADMAP.md` (items 12-14), then your memory notes `current-state` and
`operator-rules`. The operator is not a quant, trades by hand, and asked to be told only when a decision of theirs is
needed or the result is in.

## The operator's go-ahead (verbatim, 2026-12-21, logged in `docs/OPERATOR_COMMENTS.md`)

"Ok I don't want to work with p-14 or p-15. Just test the baselines in 2.1 and I will ask questions after."

Read as: 2.1 is approved through to an audited result. **P-14 and P-15 are dropped** from Lucid's baselines. Take
the judging defaults below, record each one in the declaration as the lead's default, and do not stop for a sign-off
unless a circuit breaker fires (2 red-team BLOCK cycles; a third fix round; a projection over 48 hours) or a choice
would weaken a safeguard. The operator will ask questions after the result.

## What 1.2 established (all in prop-fastlane, `C:\Users\resni\prop-fastlane`, local git only, never push)

- Declaration `research/DECL_lucid_brackets_v6_2026-12-20.md`, pinned at `ea8825e` (LF sha256
  `245f84cfcdf28d214513a90eb994e3274fc964eaaf01d2ec698158e51ae50774`).
- Result `results/lucid_brackets_20261220_235601_52ddec0/` (report section 1 = the box per block; the CSV per bracket
  x block x year; census; regime / overlap note); C7 `results/lucid_brackets_c7_20261220_235949_09d6e76/` (removed no
  box cell; stop overshoot median 2 ticks in every block, 95th percentile 12-14 ticks); recount and synthetic controls
  beside; audit `results/AUDIT_lucid_brackets_20261220_235601_52ddec0.md` (PASS with notes F1-F9).
- The box: fixed stop (points) x reward-to-risk per block. Asia [18:15, 03:00), London [03:00, 09:30), New York
  morning [09:30, 12:00), New York afternoon [12:00, 16:45 flat) ET. Read the cells from the report / CSV; never type
  them.
- Fill model: entry 1 tick against at the mark minute's open, levels set from the fill; stop fills 2 ticks beyond (or
  beyond a gapped open); target needs 1 tick through; same minute = loss. prop-fastlane's `fastlane/engine.py`
  `Execution` already has `entry_slip_ticks`, `slip_ticks`, `target_through_ticks`.
- Contracts: risk / (stop x $20), whole minis then micros; evaluation cap 4 minis (third party, accepted for modelling),
  funded tiers 2/3/4 minis (verified); "whole minis only" brackets need risk = stop x $20 x a whole number.
- News (option B, scheduled releases only): no entry when a release falls from t - 30 to t + 120 minutes; about a
  quarter of New York morning slots are skipped each year (report section 6, census.csv): this sets how often a chosen
  entry time is available (trade supply).
- Flat 16:45 ET (third party, accepted); CME's daily halt 16:15-16:30 ET before 2021-06-28. Up to about 1 trade in 10
  may still be open at the flat: model the flat exit.
- Audit notes to carry: F1 every entry cutoff is the 120-minute fallback (set by holiday / early-close sessions); F8
  the stop slip's 95th percentile is far above the 2-tick model (run a stress beside the main reading); F9 the news
  calendars are incomplete (BLS 08:30 only, no ISM / JOLTS, Conference Board from Oct 2022) and Lucid's close and
  evaluation cap are third-party reads (confirm before buying).

## The judging defaults (the lead's; record them, the operator may ask after)

1. **Score:** the benchmark contract as pinned (see `pipeline-map.html`, the "Scoring & Benchmark Contract" card, and
   `%LOCALAPPDATA%\stage2-extended-evidence\source_of_truth_audit_2026-12-20.md`); where it has no pinned composite for
   Lucid, CHARTER section 2's fallback: P under the bankroll stop. The three gaps the audit found (worst-timed-start
   bankroll, month 1-3 lines, payout ratio) are **reported beside, never deciding**. P is the share of simulated users
   ahead in cash, never a payout chance.
2. **Baselines:** the naive coin re-run on Lucid's rules (the clean baseline) and **P-16 translated to Lucid as a
   comparator only** (never a candidate; labelled "designed with 2024-2026 visible"; its 37.5-point stop is off the
   1.2 grid: declare how it is translated). No P-14, no P-15.
3. **"Best" means best on 2020-2023 only**: a candidate until the one sealed check (step 4.2). Nothing from 2024-01-02
   on is read (`fastlane/guard.py` seal 2023-12-29).
4. **Accounts:** fixed at the operator's latest choice, 3 (2026-12-20); 5 (CHARTER: "five accounts in all") reported
   beside, never deciding. Flag the conflict in the report for the operator's questions.

## The steps (same path as 1.2)

0. **Compute first (E-333):** designs x users x start days x sessions x measured cost a unit; above 48 hours redesign.
1. **Facts sheet by script** from the 1.2 result files only (allowed brackets per block, contract arithmetic per
   phase under the caps, trade supply per entry time from the census); no typed number.
2. **Declaration** `research/DECL_lucid_coinflip_baseline_2026-12-21.md` in prop-fastlane: every parameter classed
   fixed / searched / dropped. Fixed: Lucid's rules (`firms/lucid_flex_50k.yaml`, plan tag LucidFlex 50K), one trade
   per account per day, no two positions at once, no opposite positions across accounts, the 1.2 fill model, the 16:45
   flat. Searched: dollar risk and reward-to-risk per phase (evaluation, first funded trade, later funded trades), the
   stop and the entry block / time, **only inside the 1.2 box**. Dropped here: ATR stops; mid-account switching (2.2);
   entry delay (3.1); entry triggers (3.2); slot rotation (4.1). Fresh seeds, fixed in the file. The slippage stress.
3. **Red-team** the declaration (blocking only on the five material classes, E-326); fix; pin by LF sha256 committed
   with its review.
4. **Build** in prop-fastlane worktrees under `%LOCALAPPDATA%\prop-fastlane-wt\`; reuse `fastlane/engine.py`; tests;
   an independent check of at least the naive-coin baseline's key numbers.
5. **Timing pilot**, then **one run** from a clean detached checkout under `run.lock` (S2X `scripts/run_lock.py`;
   **stop if the take is refused**; `git status` empty first; `OMP_NUM_THREADS=2`), watched to its exit.
6. **Collect** into prop-fastlane `results/` with manifests; commit only your own rows of `results/trials.csv` (the
   execution-rules line has ~45,800 uncommitted rows in it: stage via the index, as commit `2570e79` did).
7. **Auditor**, then update `ROADMAP.md` (item 14 -> done), `pipeline-map.html` (Lucid 2.1 card) and memory; then the
   operator hears the result in plain words (problem / result / what to look at).
8. **Campaign Studio** (the operator's visual review) only after: the export machine-audit (memory `studio-contact`),
   and the operator's own yes typed in the Studio chat for the pin move. Warn the Studio chat before any prop-fastlane
   commit (find it with ListAgents; if it is not running, say so in the commit message).

## Hard limits (from CLAUDE.md and memory; never weakened)

Never read 2024-01-02 onward; never fetch firm sites (Lucid included); no automated or API order entry; never
authorise a payment; `vendor/` read-only; licensed data never copied into a repository; no result number typed into a
document; record every operator comment in `docs/OPERATOR_COMMENTS.md` before replying, and every finished step in
`ROADMAP.md` in the same commit; approve-before-new-tasks for anything outside 2.1 (E-457); circuit breakers
(E-384 (6)).

## Leftovers to mention, not to act on without a yes

Worktrees `%LOCALAPPDATA%\prop-fastlane-wt\brackets-main|brackets-recount|brackets-1s` and run checkouts
`%LOCALAPPDATA%\prop-fastlane-runs\lucid12_52ddec0|lucid12_09d6e76` (their branches merged); the 1-second cache
`%LOCALAPPDATA%\prop-fastlane-cache\nq_1s_2023H1\` (licensed, keep for 1.2's record); `databento-dbn` and `zstandard`
installed with `--no-deps`.

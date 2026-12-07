# Operator-intent audit: what else limits the research in a way the operator may not want (2026-12-07)

Read-only audit for the lead. Nothing in the repository was written or edited. No result file was opened and no
statistic was computed from outcomes. The only counts below are (i) a line count of a public release calendar and
(ii) textbook sampling arithmetic from definitions. Every item cites file and section or row. "Origin" classes:
(a) a verified firm rule, (b) the operator's own decision, (c) a statistical safeguard, (d) a default or convenience
nobody chose deliberately.

## Plain-words summary (ranked, most limiting first)

1. **One reward-to-risk ratio for the whole design, and no phase-specific sizing.** Your stage-1 map is "RR, SL, TP
   by account phase". The new search gives every design ONE RR (w) for every session and for both the evaluation and
   the funded account. The stop-and-size-by-account-state lever (A17), routing (A15) and the flip policy (A1/A2) are
   switched off only because the code is not wired. The four baselines keep their phase and state tables, so the
   designs are handicapped against them. Nobody chose this; it is build scope. **Biggest single limiter.**
2. **Small predictive value earns nothing (your item 1).** It is only a floor ("do no harm"). The two triggers on
   offer (a breakout and a resting-level fade), the feature library, and the admission filter T7 are all parked or
   unwired. So the stage-2 aim of "features and triggers that raise win rate and RR" has no way to show up. A
   2-point win-rate edge also cannot be seen in 2.5 years of data (arithmetic below), so crediting it needs a declared
   rule, not an estimate from the held-out years.
3. **Topstep's cap-doubling Daily Loss Limit election is dropped.** It is a verified rule: adding the $1,000 DLL when
   you buy a Combine doubles the per-payout cap (50K Standard $2,000 to $4,000). It is the most direct lever on the
   firm's asymmetry. It is dropped because the engine has no DLL model, not because of any decision.
4. **One position at a time across all accounts, five minutes flat.** This is your own strict rule (Oct 2026), stricter
   than Topstep's (which bars only opposite positions). It caps trades per day and speed. Overlap is also refused in
   the new search for a technical reason (no joint outcome redraw).
5. **Payout request size and timing are held at "maximum, every eligible close".** The ledger calls the amount rule
   "unstated", yet Topstep's own payout page shows requests below the maximum. Choosing how much to take decides whether
   a funded account survives to pay again.
6. **News handling is stricter than Topstep's text.** About one weekday in four has an 08:30 ET release, and the
   house rules bar entries before 07:35 CT on those days and all of FOMC days. You observed that payouts concentrate in
   high-range days and sessions, and these are among them. Your own ruling said "no trading during news hours", not whole days.
7. **Workload ceilings (orders a day, accounts at once) are set from the baselines' values**, not from what you can
   physically manage by hand. Only you know that number.
8. **Resolution rules shrink the usable RR and stop range** (at most 5 % of trades may reach the 15:10 flatten; no time
   stops; a "resolution region" the lead drew after a diagnostic). The 5 % is yours; the region is the lead's.
9. **Prior answers are not a starting point.** The search deliberately starts away from Stage 2's registered plans
   because they were chosen using data through mid-2026. Reasonable (c), but it is the opposite of "build on prior
   answers" and the trade should be shown to you.
10. Smaller items: micros-only dropped (no adapter), resets dropped (no adapter), breakeven and partial exits dropped,
    state table solved at an edge of -0.05, a one-firm-per-design rule, and a 2020-2023 search window that misses the
    2025-26 high-range years.

Keep as they are: the 15:10 CT flatten (verified rule), hand entry only (your rule; bans), 0 % denial / placement off /
Focused Trader off (your rules), the held-out single-use test and its level, the no-opposite-positions rule, no
copy-trading, all five sessions allowed, latency 5/3/2 minutes.

## Full ranked table

Rank = plausible limit on finding a profitable playbook for this operator. "Rec" = keep / lever (searched or probed) /
operator's choice.

| # | Item (plain words) | Where written | Origin | What it costs the aim | Rec |
|---|---|---|---|---|---|
| 1 | One RR per design (S2), same in every session and in both phases; A1/A2 flip held at steady; A17 state sizing and A15 routing "held until wired" at none / longest_waiting; baselines keep their registered per-state RR and sizing. | `prereg/DRAFT_F-13_topstep_survey.md` section 3 table rows S2, A1, A2, A15, A17; section 1 "same convention, one difference declared" (R schedule); `docs/plans/LEVER_TABLE_topstep50k.md` rows A15, A17 and interpretation 14; `TASK_QUEUE.md` Q-203 (still queued); `docs/audits/phase0/C_engine_assumptions.md` section 4 (the baselines' table). | (d). The rows say why: a per-trade-w reader "would be new code beyond this search's frozen scope (E-294 (5))" (route c3 read, m-5); A15/A17 unwired (E-261, Q-188c). Not an operator or firm choice. | The operator's stage-1 deliverable (RR/SL/TP by phase) cannot be produced. Value map says a win is worth most on the funded opening trade; one w cannot exploit that. Design is held to fewer options than the baselines (the draft admits this, "the designs' options are the narrower"). | **Lever.** Highest-value item. Searched: w per phase (evaluation vs funded, perhaps funded opening trade vs later), A17 wired (Q-203), flip policy stream. Needs a re-declaration (new space digest), not a patch of F-13 after pin. |
| 2 | A trigger's real win-rate edge is not credited; the side is a no-harm floor only. T1 narrowed to `p14` and `rl3`; feature library (family B) parked; T7 admission held `off`. Side rules fixed (`with_breakout`, `fade`). | `CHARTER.md` 3.2, 3.5; `DECISIONS.md` E-208 (family B parked), E-210, E-221 (O-4), E-297 (2) (T1 narrowed); draft section 3 rows T1, T7, T8; section 4 side rule. | (b)+(c). Zero edge was the operator's choice (E-207/E-210) to avoid trusting backtest edges; the no-harm form is the lead's O-4 ruling by delegation. The narrowing to two sources is the lead's (E-297 (2)); T7 is (d) (unwired). | 47 % at 1:1 vs 45 % at 1:1 is invisible to the pass line; triggers are scored only on supply, timing and speed. Only two triggers exist. Operator's stage 2 (features raising win rate and RR) is effectively out of scope. | **Operator's choice**, then lever. Options: (i) credit a declared, search-years-only lower-bound edge per trigger (the retired `verdict` arm did this; CHARTER 3.10), (ii) a separate "as-traded" composite shown beside, (iii) keep zero edge. Wire T7; un-park filters with E-023's placebo-selection twin. Power arithmetic below. |
| 3 | Daily-Loss-Limit cap-doubling election (A14) dropped. | draft section 3 row A14; `LEVER_TABLE` row A14; `DECISIONS.md` E-315 (4); RD-05 2.3. | The rule is (a): `vendor/stage2/config/rules.yaml:1219` `dll_offer_status` (articles 8284233, 10490293, read 2026-11-14: "Traders who voluntarily add a Daily Loss Limit to their account unlock double per-request payout caps"; 50K Standard $2,000 to $4,000, Consistency $3,000 to $6,000; "new Trading Combine purchases" only; "Limited Time Offering", no published end). The drop is (d): "a different account", no DLL in any draw. | A funded win is paid and a funded loss costs only fees; doubling the payout cap raises the paid win per request at the same loss. This is the asymmetry the operator wants. | **Lever (searched)** once an adapter models a $1,000 daily stop for evaluation and funded. State the "limited time" risk as a sensitivity (offer could end). Declare: mechanism (cap x2, day stops at $1,000, fixed at checkout, `10490293`), supply (daily-stop trades lost), place in the lever table as an A-row beside A4. |
| 4 | One position open at a time across ALL accounts and five minutes flat between trades; overlap refused in F-13 (`overlap` = refused, `firms` = one). | `CHARTER.md` 3.4, 4; draft section 5 m-2, section 4 contract-fit rows; `vendor/stage2/DECISIONS.md` D-409 (operator's R2), D-429, D-160, D-353. | (b)+(c). D-409: operator "Strict: one trade at a time"; the row itself says it is "stricter than the firm's written one (no opposite positions across accounts, 13747047, 10296582)". The 5-minute gap is D-160's clock-skew safety (c). F-13's refusal of overlap is (d): the joint redraw (design note 1.6) was "not adopted here". | Caps trades a day and speed to first payout; blocks two components running at once on different accounts. Both trades same side at once is not barred by the firm's text, but copying one trade across accounts is tier 1; two different components at the same moment are not copies. | **Operator's choice.** Explain the difference (opposite = firm's rule; one-at-a-time = theirs). If relaxed, probe "overlap same-side, different components, 1-minute gap" which needs m-2's joint redraw built first. |
| 5 | Payout request amount held at `max` (A19) and cadence fixed at "every eligible close" (A20); first-request rule searched only as `elig` / `lock`. | draft section 3 rows A18, A19, A20; ledger `config/rules_extended.yaml:2207` `payout_request_amount_choice` = unstated. | (a)/(c): unstated, so refused. But the same page (8284233, quoted in that row) shows requests below the maximum ("Take $1,800 Payout" from a $4,000 balance whose 50 % maximum is $2,000; "Take $2,000" from $4,500). | How much is withdrawn sets the balance left above the loss floor, so funded-account lifetime and the number of payouts (measure 31). Maximum-always is possibly the worst policy for survival. | **Lever, after re-verification.** Ask the rules-verifier whether the examples plus "Max Payout per request: 50 %" suffice to verify "any amount from $125 to the maximum" (or find the request-form text). If still unstated, keep `max` with `half` beside as now. |
| 6 | News: no entry before 07:35 CT on any BLS 08:30 ET release day; FOMC days out; no max-size position across any release; no entry or fill inside a "verified news window". | `CHARTER.md` 4 and E-210 amendment; draft section 4 contract-fit rows; `config/rules_extended.yaml:1996` (10305426) and `max_size_into_major_news_scope` = unstated. | Mixed. (b) the operator's E-202 (2)(a): "no trading during news hours" (hours, a window). (a) the firm bars "purposefully trading your full Maximum Position Size directly into a scheduled major news event" and names no release. The whole-day BLS and FOMC exclusions and "every BLS release" are the lead's / gatekeeper's reading (d)/(c). | `vendor/stage2/data/release_days_0830_2009_2025.csv` plus `..._2026.csv` hold about 1,075 release-day rows over 2009 to mid-2026, about 60 a year, about one weekday in four (line counts only; I did not check which of them the schedule builder voids). Evening, Asia and London sessions on those days, and all of FOMC days, are gone. These are the high-range days where you saw payouts concentrate. | **Operator's choice.** Narrow to the actual window (flat or out at release, which the firm's text asks for) and treat the full-size rule as a size cap across a release (lever: share of max size through a release). Keep tier-1 count. |
| 7 | Workload ceilings `orders_max_p90` and `accounts_max_p90` set at the worst baseline's value (the guard rail). Joint account cap lifted for designs but bounded by this limit. | `docs/plans/WAVE42_SETTING_RULE.md` section 6; draft section 1 (joint cap), section 7 limits row; CHARTER 3.5 "Any hour". | (d)/(c): the lead's rule by delegation (E-221). The operator ruled no cap on hours, not on orders or accounts. | More funded seats and more orders a day is exactly how the asymmetry scales; a ceiling at the baseline's level can fail the very designs the operator wants. | **Operator's choice**, one plain question: how many accounts and how many hand orders a day can you run? Pin those two numbers, not baseline-derived ones. |
| 8 | Resolution rules: every trade must resolve at stop or target; at most 5 % reach the 15:10 flatten; no time stops; plus F-13's "resolution region" capping the stop multiple k at the design's w, so high RR is rarer. | `CHARTER.md` 4; draft section 3 rows S6, S1, S2 and "The resolution region (Q-264)"; `vendor/stage2/DECISIONS.md` D-212, D-308; `DECISIONS.md` Q-264 rulings. | 15:10 flatten is (a) (Stage 2 D-212 cites 8284206 `permitted_products`). "Every trade resolves, 5 %" is (b) (operator quotes in D-212, D-308: "all trades need to resolve ... or else it messed with the RR geometry"). The region is the lead's (labelled chosen after Q-263/Q-264 diagnostics, section 16). | Caps usable RR and stop widths per session and keeps late-session entries out; the operator's stage-1 RR search is narrowed before it starts. Time stops are barred though R-10 already supplies a zero-expectation redraw for time-limited trades. | **Keep** the 5 % and the flatten. **Operator's choice**: whether a probed max-hold lever (S6) is worth reopening, since R-10 already has the redraw. Ask the lead to print each session's feasible (k, w) region to the operator in plain words. |
| 9 | The search does not start near Stage 2's registered plans or Stage 1's parameters. | draft section 0 (last sentence of second paragraph); `DECISIONS.md` E-208; CHARTER 3.6 (b) ledger. | (c). Those plans were chosen on the whole window, which includes the held-out years. | Opposite of "build on prior answers": the search re-finds things (stop band, breakout timing) the operator already has. P-14's breakout is kept as trigger `p14`; its rung map, state table and R* are not. | **Operator's choice.** Task: provenance check of Stage 1's parameters; if Stage 1 never read 2024 or later, they are a legitimate prior and can seed the survey; Stage 2's registered tables cannot (held-out use). |
| 10 | State table (the baselines' sizing) solved once at edge -0.05, independent trades, uniform edge across R, for FV3-C's rungs (12.5 and 25 points). | `docs/audits/phase0/C_engine_assumptions.md` section 4 (a), (b); `vendor/stage2/DECISIONS.md` D-290 grid, D-502, D-563. | (c)/(d): the lowest edge on the solved grid `[-0.05, -0.025, 0.0, 0.025, 0.05, 0.10]`; a conservative fixed choice. "Without the contract cap": I did not find that phrase and could not verify it; I did not trace the table's contract limits. | Sizing designed for a negative edge is not the optimum for zero or small positive edge, so it understates what credited predictive value would be worth. It also fixes the baselines' bar. | **Lever / task.** If item 2 is credited, the table must be re-solved at the trigger's declared edge (grid already has 0.0 to 0.10); the solve exists. Worker task, heavy. |
| 11 | Instrument mix held at `mixed`; MNQ-only (and minis-only) dropped. | draft section 3 row S5; E-315 (2). | (d): no adapter prices an MNQ-only trade. | Micro-only gives finer risk steps (funded risk granularity, the opening-trade risk); likely small but real for item 1's phase sizing. | **Probe lever** once item 1 is built; adapter and identity first. |
| 12 | Breakeven move dropped for designs (baselines keep theirs); partial exits and scaling in dropped. | draft section 3 rows S7, S8; `config/rules_extended.yaml:168`. | (a)/(b): Topstep prohibits "tight brackets or auto-breakeven to take advantage of favorable SIM fills" (10305426, read 2026-11-15), which the page frames as "intentional and systematic ... hundreds or thousands of trades per day ... durations measured in seconds". The drop of partials is (d). | A hand-moved breakeven on minutes-long trades is not what the page describes, but it is conduct-adjacent; baselines having it while designs do not is a comparison asymmetry. | **Operator's choice** (conduct risk is theirs). If yes, probe, with tier-1 count. |
| 13 | Resets dropped (A13). | draft section 3 row A13; RD-03 2.5. | (d): no adapter for `reset_rebill_push`. | A reset vs a new Combine is a cost-per-pass lever. | **Lever** after the adapter; low priority. |
| 14 | Funded Consistency-path best-day cap is not in the engine; `cap` is evaluation only. | draft section 3 row A3. | (d). | Possibly mis-prices the Consistency payout path (A5), a fidelity issue more than a limit. | **Task**: say so beside any A5 `consistency` result; build later. |
| 15 | Search years 2020-2023 only; held-out 2024 to 2026-07-16 spent once; no data purchase; 12-month embargo at the window's end. | `CHARTER.md` 3.6, 3.7; E-208, E-221 ("hold off on data buy"). | (c) and (b). | The 2025 to 2026 high-range years (where you saw payouts concentrate) are not available to tune on. Power is low for rare or small effects. | **Keep** the single-use test. Put once more to the operator: free QuantConnect 2009+ NQ/ES history costs no purchase, only setup (`docs/OPERATOR_SETUP.md`); it is the only way to widen the search years. |
| 16 | Each design is one firm; no cross-firm schedule. | draft section 3 combinations refused; CHARTER 3.6. | (d)/(c). | Matters only when other firms are added. | **Keep** for now. |
| 17 | Composite: six equal weights; P is months 1 to 3; every start day equal weight; ruin and bankroll score inactivity as best. | `docs/plans/WAVE42_SETTING_RULE.md` 4.1 to 4.3; MEASURES.md section 2. | (c)/(lead, by delegation). | Treats all start days alike; payouts that depend on a high-range regime appear as luck of the start day, not as a design that waits for them. | **Keep**; add a vol-regime gate lever (below) so a design can legitimately target regimes. |

Not limits, to clear up: "one trade per account per day" is NOT fixed (A3 `one`/`all`/`cap` is searched). The five
sessions are all allowed. L = 5, 3, 2 is searched (T4); the operator's "never below about 2" is already the floor.

## The arithmetic behind item 2 (definitions only, no data)

The standard error of a win rate near one half is 0.5 divided by the square root of n. To see a 2-point edge (47 % vs
45 %) at about 1.65 standard errors needs roughly 1,700 trades per trigger; at the pinned level 0.05 / (k (k+1)) with k
= 13 (about 0.00027, z about 3.5) it needs roughly 7,500. A trigger offered a few times a day over 2.5 held-out years
yields a few hundred to a couple of thousand trades. So a "small predictive value" can be credited only by a
declared prior or a search-years lower bound, never by the held-out test finding it. This is a statement about the
test's power, not about any trigger.

## Candidate levers this audit would add (what each would need to declare)

| Candidate | Mechanism and supply | Contract fit (CHARTER 4) | Place in the lever space | What it adds to a journey |
|---|---|---|---|---|
| Per-phase RR (w_eval, w_funded, funded opening) and wired A17 | Each trade read at its phase's w; reader for per-trade w (E-294 (5) scope); A17 per `lever_space.state_risk` | Same stop band, 90 % realised risk, 5 % flatten via the resolution region per phase | S2 split into S2e, S2f; A17 released | Operator's stage-1 map; sizes the funded opening where a win is worth most |
| DLL election | Day stop at the DLL amount; payout cap x2 at purchase; sensitivity to the offer ending | Verified rows 8284233, 10490293; no hedging, no news issue | New A-row beside A4, replaces dropped A14 | Larger paid wins per request |
| Payout request fraction | Request any amount from `payout_min` to the maximum (after re-verification) | Rows `payout_min` 125, `payout_max_frac_of_balance` 0.5, caps | A19 un-held, with A20 cadence | Funded-account survival and payout count |
| Vol-regime / day-selection gate | Trade only when the prior-20-session range (already `trail20_range_pts`, known before the session) is in a band; hand-executable as a morning check | Causal, search-year thresholds, counts as a no-trade lever (E-023 twin) | Next to T7 as an admission rule | Under the convention, wide-range days resolve faster and carry fixed costs on fewer micros, which matches the operator's observation; supply cost reported |
| News policy: window-only vs whole-day; size share through a release | Out of the window and below full size across it | Tier 1 count on every path (draft section 4) | New T-row (news policy) | Recovers evening/Asia/London supply on release days and FOMC days |
| Overlap same-side, different components | Joint redraw of simultaneous trades (m-2) | Opposite sides refused; no copied trade | Overlap mode from `refused` | Speed and supply |
| Micros only | Adapter pricing MNQ fees as the evaluation does | Allowance counted in micros | S5 level restored | Finer risk steps |

## What I could not verify

- The phrase "state table solved without the contract cap": not found in the files I read.
- Which BLS releases the schedule builder voids (all 8:30 ET releases or the major set); the calendar file lists all.
- Whether Stage 1's parameters were fitted on 2024-or-later data: Stage 1 documents were not read.
- Whether the payout page's example amounts suffice to verify the request-amount rule: that is the rules-verifier's.

## Proposed TASK_QUEUE lines

- `| Q-nnn | Operator-intent re-declaration: per-phase RR, A17/A15 wired (Q-203), DLL election, payout request fraction as a new space; rules-verifier check of payout_request_amount_choice | wt-levels / wt-verify | proposed | Q-203 | light then FULL | E-nnn |`
- `| Q-nnn | Operator brief: five plain choices (credit small edge; one-at-a-time rule; news days vs windows; accounts and orders a day you can run; whether to use Stage 1 parameters as a prior) | lead | proposed | - | light | - |`

Sources read: `CHARTER.md`; `DIRECTIVE.md`; `LEAD_ORIENTATION.md`; `CLAUDE.md`; `docs/MEASURES.md` section 2; the F-13 draft
sections 0, 1, 3, 4, 5, 10, 11; `docs/plans/WAVE42_SETTING_RULE.md` sections 4 and 6; `docs/plans/LEVER_TABLE_topstep50k.md`
rows; `DECISIONS.md` E-008, E-202, E-203, E-208, E-221, E-297, E-315; `vendor/stage2/DECISIONS.md` D-145, D-160, D-212, D-234,
D-289, D-308, D-313, D-318, D-353, D-409, D-428, D-429; `config/rules_extended.yaml` rows read 2026-11-15/16;
`vendor/stage2/config/rules.yaml:1219`; `docs/audits/phase0/C_engine_assumptions.md` section 4.

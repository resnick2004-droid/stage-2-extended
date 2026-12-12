# F-XX: the combined Topstep $50K survey on NQ -- `p14` and `rl3`, the evaluation's risk, per-phase reward-to-risk, the daily loss limit, rotation and sizing (Q-297), declared

**Status: declared (text 1, Q-297), drafted on `prereg/TEMPLATE_design_search.md` text v3, whose LF sha256
`876be096402fc7d024037a9a81a2bef1fd2852f7ba1714c3389c23007b4ddc09` E-284 pins.** The task is Q-297, the combined
survey's declaration within E-385 (2)'s bounds and under the lead's rulings E-410 (1) to (10), made before any of its
bars is read. The id `F-XX` is the gatekeeper's to replace at the pin. The search takes no k (E-204): the held-out
test's declaration takes the one k of NQ's joint test, k = 13 the next (CHARTER 3.7). It is **Topstep's member design
search** if its hash row comes before the membership event (section 2). It borrows the machinery of the shelved,
unpinned F-13 draft (`prereg/DRAFT_F-13_topstep_survey.md`, blob `61afea3`, LF sha256
`a4b7b9fe18031f0c3994458a60da175e8b275dc141c133724251c36292459c07`, E-384 (1)) by citing its section and that hash;
**a cited F-13 rule is adopted as that text writes it unless this file states a change**, and every change is stated
where it applies.

**Declaration kind: design search.**

**Where each of E-410's rulings is answered.**

| E-410 | the ruling, in short | answered in |
|---|---|---|
| (1) | the real path reads 2020-2023 whole | sections 2, 10 (b) |
| (2) | `p14` and `rl3` at F-13's central settings; `pd` resolved against the code | sections 3 (T1), 4 (the component table) |
| (3) | the evaluation's asked risk at $1,000, $1,500, $2,000; the funded dollars from P-16's state table | section 3 (S3, S4) |
| (4) | four per-phase archetypes | section 3 (S2) |
| (5) | rotation and sizing at two settings, the second named with its reason | section 3 (A15 and A17) |
| (6) | every other lever fixed at a cited value | section 3 (the lever table) |
| (7) | the news base case, the conduct mechanism, flatten-at-window as a stress | sections 4 (the contract fit), 6 (the stress readings), 11 |
| (8) | F-13's sizes; baselines reused only where paired | sections 1 (the baselines), 6 (the sizes) |
| (9) | 2 x 3 x 4 x 2 x 2 = 96 cells; the stage-1 prune void | sections 6, 13 |
| (10) | the compute arithmetic first; Q-297a's measured costs | section 6 (the cost) |

**What stands before the pin (the build, each item tested, none a reading of an outcome).** The text is final in its
rules; the items below are code or records it names, each landed and cited before the hash row, the pin refused
until every one holds (section 14 step 2):

1. **Q-297a's measured costs** (E-410 (10)): the extended cost pilot's rows, one cell each of per-phase w, the daily
   loss limit, A17 `floor_target`, `rl3` and the five-session schedule, cost rows only, run once by the lead under
   `run.lock`; section 6's placeholder filled from them by the rule written there, and the core count of E-320 (4)
   reconciled (12 against r10's manifest's 24).
2. **Per-phase w through the screen and the reading** (Q-203c, E-402): the screen's `unresolved_share` and
   `pair_share` read on every phase's trades at that phase's own w, lifting today's refusal of a per-phase table by
   name (E-402 (2) m-2, as fixed under E-405); the survey's caches, `point_id` and the variants ledger keyed on
   `phase_w` (E-402 (2) m-1, as fixed); the playbook's per-phase lines (the playbook refuses a per-phase design today,
   E-402 (1)).
3. **Per-phase funded dollars:** the funded opening's asked risk and the asked risk after it, each its own key on the
   design and in the job (`survey_runner.job_args` takes one funded risk today), with a test that one dollar figure
   for both reproduces master byte for byte, as Q-203c's one-w default does.
4. **E-405 (4)'s carried items, first, before A14 is wired into the survey:** m-1 (`ElectedDraw` ends the day only
   when the trade was capped by the day's room, `room_capped`); m-2 (A17 refused under the Responsible Trading
   Program even with the election); m-4 (the mutant that bypasses `check_election`); m-5 (`Route.design_id` and
   `point_id` carry A14); and m-6's beside items (section 11).
5. **A14, A15 and A17 in the survey's space and spec** at exactly this file's levels (section 3), the space refusing
   any other level.
6. **The news rule of section 4** in the schedule builder for designs and baselines alike: no entry and no fill of a
   new position inside any window, positions held through it, no FOMC whole-day exclusion (`ts_news`'s
   `DayContext.fomc` not set for this family), with a test that a window opens no position and flattens none.
7. **The conduct mechanism M3 of section 4** (the stand-aside at full size before a major release) with a planted
   violation that the refusing count still catches when the mechanism is removed.
8. **The resolution map re-run** under section 4's news rule on the search years 2020-2023 whole
   (`scripts/f13_resolution_map.py`, one clean run, its stop reference with it), the stops of section 3 set from it.
9. **The stop band of section 4** (one band for every cell) and the removal of F-13 round 4's risk bound for this
   family (section 3, S3), with a test that the route reads the declared band and no risk bound.
10. **The real path on 2020-2023 whole** (E-410 (1)): F-13 text 3's refusals of a real-path key dated 2022 or 2023
    (its head's item 14 (v)) removed for this family, with a test that the real path's block is 2020-01-02 to
    2023-12-29 and nothing later.
11. **This family's seed module**: the roles of section 12 registered under part ids of their own (as
    `extended/survey_seeds.py` registers F-13's, E-313 (1)), the guard test's declared uses extended to it in the same
    commit.
12. **The flatten-at-window stress reading** (section 6): the finalists and the baselines read under E-223 M-4's
    convention, beside only, its arm keyed apart.
13. **E-409 (3)'s carried reporting items:** the beside items F-15's run 2 lacked (offers skipped while busy,
    stand-aside days by reason, offers a session, the required trade count), the recompute's equality written to the
    manifest and the log, and the read-ledger line count corrected -- each in this family's reading and manifest.
14. **The light synthetic experiment of the full read's m-8** (R-10's sizes, section 5): its result file or
    exploratory record cited in the pinning row. Its queue item (Q-198) was closed by E-384 (4)'s archive; the lead
    re-opens it or rules it waived for this family (an open question of the hand-back).
15. **H3-D's declaration pinned** (`prereg/DRAFT_H3_three_way_deciding.md`, a draft at this commit): section 9's
    placeholder filled by its LF sha256 and pinning row.
16. **The identities on record as holding before the first read** (section 14 step 2): `identity/stage2_identity.py`,
    B-I1 to B-I3 (section 1), the screen's identity and the stop-column check on the built per-phase, election and
    news code, each a clean run under `run.lock`.

**Its departures from CHARTER, each stated for the lead's ruling row.** **3.3 (b), (c) and (d):** no space-filling
sample, no surrogate, no rounds -- a declared grid of E-410 (9)'s 96 cells, every cell read (E-372 (1): build on
answers on record). **3.3 (g):** L is fixed at the reference five minutes with three and two minutes counted probes on
the finalists (E-372 (4)), not a grid axis. **CHARTER 4's news clauses:** the BLS 07:35 CT and FOMC-day exclusions and
the flatten of a position open at a news window's start are replaced, for designs and baselines alike, by the
operator's rule (E-372 (6)) as E-410 (7) reads it -- no entry inside a window, positions held through it -- with the
flatten kept as a stress reading beside (section 4). **The stop band:** one band for every cell, the Combine row at
Stage 2's risk, not each design's own at its risks (section 4's first row).

## 0. In plain words (for the operator)

This search looks for the best way to run five Topstep $50K accounts by hand on NQ, judged on the user's whole journey
-- the least money at risk, the fastest and cheapest pass and payout, a steady income, the least chance of running out
-- when direction is removed (each trade's outcome redrawn at the fair odds of its bracket). It reads only 2020 to
2023. It does not search everything: it fixes every setting a firm rule, Stage 2 or you already answered, and tries
the five open questions together, each at a few values:

- **which trigger** (searched, 2 values): P-14's 30-minute breakout in every session, or the resting orders at the
  prior day's high and low in the New York morning with the breakout in the other sessions;
- **how much to risk on an evaluation trade** (searched, 3 values): $1,000, $1,500 or $2,000, the amount asked for;
  the size is then cut to whole micros and to the account's limits, as the registered plans do;
- **the reward-to-risk in each phase** (searched, 4 named sets): the evaluation, the funded account's first trade,
  and the funded trades after it -- 1/1/1, 1.5/3/1 (P-14's and P-16's own), 2/3/1, 1.5/1/1;
- **the $1,000 daily loss limit you can choose at checkout** (searched, 2 values): on or off;
- **which account takes the next trade and how big** (searched, 2 settings): P-16's own (the account waiting longest,
  the same asked risk in every state), or the same routing with the size cut as an account nears its floor or its
  target.

That is 2 x 3 x 4 x 2 x 2 = 96 designs. Fixed: all five sessions; five minutes from alert to order by hand (three and
two minutes tried only on the finalists); one trade per account per day; no two positions open at once; five accounts
in all; trades allowed on news days but never entered within five minutes of a scheduled release, positions held
through it. Each design is screened, the best 8 are read again on more coin draws, the best 2 are read a third time on
fresh draws, and a design is kept only if it beats every baseline (the naive coin, P-14, P-15 and P-16) on the pinned
score, sits inside every limit and holds every floor, its neighbours at the next risk level holding too. Kept designs
are the finalists; they go to the one sealed test on 2024 to mid-2026, with every other firm's finalists, read once.
What you would get: a one-page playbook per finalist (trigger, side, bracket per phase, risk, routing, sizing, the
loss-limit choice). **A fail** means the search closes with a closing row, nothing of it is rerun, it spends no k, and a
new question is a new declaration. Every setting above is classed fixed, searched or dropped in section 3.

## 1. The question, the firm and the baselines

- **The market:** NQ -- the one market this search reads, its 1-minute bars through `extended/reader.py` only
- **The firm and account:** Topstep, combine50k -- the $50K Combine and its Express Funded Account, one firm only
- Its rules are the verified ones only (CHARTER 3.1): Stage 2's ledger (`vendor/stage2/config/rules.yaml`) and this
  repository's record (`config/rules_extended.yaml`), read through `extended/firm_terms.py` by
  `extended/lever_space.py`. **Every key the search reads, with its status at this commit:** F-13's key table (its
  section 1, at the LF sha256 above) carried whole, with these changes:

  | key | where verified | status | the levers that read it |
  |---|---|---|---|
  | `dll_offer_status` | this repository's record (articles 8284233, 10490293, 14289835, read 2026-12-06) | verified | A14 (`extended/dll_election.py`, E-405) |
  | `dll_amount_50k` | Stage 2's ledger | verified | A14 (held equal to the record's quote, `dll_election.check_terms`) |
  | `xfa_std_cap`, `xfa_cons_cap` | Stage 2's ledger | verified | A14 (both caps doubled under the election only, `dll_election.elected_rules`) |
  | `tier1_news_window_bounds` | Topstep's help centre, articles 13613539 and 18515544, read 2026-12-06 | `changed`, adopted for this use (E-372 (6), E-373 (1), E-376 (1)); read only through `extended.tier1_window.load`, which accepts it as an adopted `changed` key and checks every field against the quote | the news rule (section 4): its `before_min`, `after_min`, events, `positions_may_be_held`, `pending_orders_fill` |
  | `prohibited_strategy_max_size_into_major_news` | this repository's record | verified | the conduct floor and M3 (section 4) |
  | `combine_position_size_limit`, `funded_scaling_plan` | Stage 2's ledger | verified | S9 and M3's full size (section 4) |

  F-13's row for `tier1_news_window_bounds` ("not `verified` in the record: refused at this commit") is replaced by the
  row above: Q-284's structured fields landed under E-376 (1). A14's row in F-13's table ("the dropped A14") is
  replaced by the first row.
- **The deciding files:** `extended/reader.py`, `extended/survey.py`, `scripts/survey_run.py`, `extended/survey_parts.py`, `extended/survey_seeds.py`, `extended/survey_replay.py`, `extended/survey_runner.py`, `extended/survey_playbook.py`, `extended/survey_route.py`, `extended/survey_screen.py`, `extended/survey_reading.py`, `extended/survey_parallel.py`, `extended/survey_prune.py`, `extended/resolution_range.py`, `scripts/f13_resolution_map.py`, `extended/stop_columns.py`, `extended/h4_audit.py`, `scripts/h4_rebaseline.py`, `extended/h4_collect.py`, `extended/journey_readings.py`, `extended/procmem.py`, `extended/user_readings.py`, `extended/wave42_r2.py`, `scripts/wave42_r2_apply.py`, `scripts/wave42_apply.py`, `scripts/run_clean.py`, `identity/h4_registered_constants.py`, `extended/__init__.py`, `extended/calendar_early_closes.py`, `extended/calendar_fomc_minutes.py`, `extended/campaign.py`, `extended/components.py`, `extended/day_calendar.py`, `extended/design_trades.py`, `extended/dll_election.py`, `extended/family_stats.py`, `extended/features.py`, `extended/firm_terms.py`, `extended/gate.py`, `extended/h4_coin_source.py`, `extended/journey_measures.py`, `extended/lever_space.py`, `extended/lever_space_firms.py`, `extended/levers_path.py`, `extended/levers_terms.py`, `extended/lift_bound.py`, `extended/lock_guard.py`, `extended/modes_rules.py`, `extended/modes_terms.py`, `extended/openings.py`, `extended/payout_policy.py`, `extended/pin_order.py`, `extended/place_fields.py`, `extended/place_records.py`, `extended/plateau.py`, `extended/playbook.py`, `extended/price_levels.py`, `extended/proposer.py`, `extended/replay_records.py`, `extended/results.py`, `extended/router.py`, `extended/s1_range.py`, `extended/search_calendar.py`, `extended/search_cut.py`, `extended/search_space.py`, `extended/surrogate.py`, `extended/t7_forecast.py`, `extended/three_way_baseline.py`, `extended/three_way_fastkeys.py`, `extended/three_way_firm.py`, `extended/three_way_journey.py`, `extended/three_way_keys.py`, `extended/three_way_move.py`, `extended/three_way_redraw.py`, `extended/three_way_runner.py`, `extended/three_way_s1.py`, `extended/three_way_seeds.py`, `extended/three_way_stats.py`, `extended/trigger_sides.py`, `extended/triggers.py`, `extended/user_beside.py`, `extended/user_measures.py`, `extended/vol_descriptive.py`, `extended/walker.py`, `extended/wave42.py`, `config/rules_extended.yaml`, `config/calendar_fomc_minutes.csv`, `config/calendar_early_closes.csv`, `results/h2_overnight_flags.csv`, `vendor/stage2/config/rules.yaml`, `vendor/stage2/config/fills.yaml`, `vendor/stage2/config/instruments.yaml`, `vendor/stage2/config/fv3_corrected_portfolio.yaml`, `vendor/stage2/config/atlas_a3.yaml`, `vendor/stage2/results/stop_band.csv`, `vendor/stage2/data/release_days_0830_2009_2025.csv`, `vendor/stage2/data/release_days_0830_2026.csv`, `vendor/stage2/config/sources/fomc_statements.csv`, `vendor/stage2/config/sources/fomc_statements_2020_2024q1.csv`, `vendor/stage2/config/sources/fomc_statements_2026q3.csv`, `extended/ts_news.py`, `extended/tier1_window.py`, `extended/calendar_releases.py`, `extended/calendar_bea_gdp.py`, `extended/supply_probe.py`, `config/calendar_bea_gdp_releases.csv`, `config/calendar_bea_intl_trade_releases.csv`, `config/calendar_bea_personal_income_outlays_releases.csv`, `config/calendar_census_advance_durable_goods_releases.csv`, `config/calendar_census_advance_retail_sales_releases.csv`, `config/calendar_census_construction_spending_releases.csv`, `config/calendar_census_factory_orders_releases.csv`, `config/calendar_census_new_residential_construction_releases.csv`, `config/calendar_census_new_residential_sales_releases.csv`, `config/calendar_conference_board_confidence_releases.csv`, `config/calendar_dol_ui_claims_releases.csv`, `config/calendar_eia_wpsr_releases.csv`, `config/calendar_umich_sentiment_releases.csv`, `vendor/stage2/data/releases_bls_all_2009_2025.csv`, `vendor/stage2/config/sources/eia_wpsr_release_dates.txt`, `vendor/stage2/results/u_xfa_day_budget.csv`, `results/search_calendar.csv`, `results/w42_r2_values.csv`
- **How the line is made:** F-13's line (its section 1) with the news loader `extended/ts_news.py` and the modules
  its closure adds (`extended/tier1_window.py`, `extended/calendar_releases.py`, `extended/calendar_bea_gdp.py`,
  `extended/supply_probe.py`), the publisher calendars it reads (`config/calendar_*_releases.csv`, E-383, E-387 (1)),
  the BLS schedule and EIA's dates it reads (`vendor/stage2/data/releases_bls_all_2009_2025.csv`,
  `vendor/stage2/config/sources/eia_wpsr_release_dates.txt`), P-16's state table that sets the funded dollars
  (`vendor/stage2/results/u_xfa_day_budget.csv`), the search calendar and W42-R2's pinned values
  (`results/search_calendar.csv`, E-266; `results/w42_r2_values.csv`, E-397). `tests/test_combined_survey_draft.py`
  recomputes the static import closure (`survey.closure_files`) of every listed `extended` module and refuses a
  missing one. The build's new modules (the head's items 2 to 13) join the line before the hash row, the closure
  re-checked then; every other file of the line exists at this commit.
- **Its own execution protocol** (E-202; never another firm's reused): Topstep's $50K lever table,
  `docs/plans/LEVER_TABLE_topstep50k.md` at blob `5c7d18b` (Q-151, E-211; per-date sessions E-261), loaded by
  `extended/lever_space.py`, with A14's row replaced here by the built election (E-405) and A15's and A17's rows read
  at the built levels (E-374); each trade sized by the evaluation's registered `TierSizedDraw` under the registered
  sizing rule (`survey_runner.registered_sizing`, E-313 (2)); the trigger library (`extended/triggers.py`); the route
  and the runner of F-13's build (`extended/survey_route.py`, `extended/survey_runner.py`).
- **The baselines** (CHARTER 2, 3.8 (b)): naive coin harvesting and Stage 2's P-14, P-15 and P-16, in that order.
  **The naive coin's levers are fixed by H4's declaration** (`prereg/H4_rebaseline.md`, LF sha256
  `a2c1408e8f22a3d4926248a3bf53f311f65234ce1e15399dc378ed35d4aa913c`, E-287, its section 7): an offer at every moment
  of `resolved_coin.marks()`'s grid in P-16's window `all`, unchained, market entry, L = 5, T7 off, P-16's registered
  shape, sizing, account policy and purchase budget, walked by `walker.STAGE2` with FV3's breakeven move on. **Each
  baseline runs under the design's convention** -- the reflection and the martingale-outcome reading under the same
  seed keying, the same fill and cost mechanics, no arm shift, the same verdict settings -- **at its registered
  latency** (P-14 at five minutes; P-15 and P-16 at their registered marks, latency-free; the coin at L = 5), through
  the firm path's baseline mode (`extended/three_way_baseline.py`), **with two keys changed, as F-13 text 3 changed
  them (its section 1):** the shared cap of five live accounts (the operator's ruling, E-372 (5)) and **this family's
  news calendar** (section 4: designs and baselines on one calendar). Each baseline keeps its registered routing and
  sizing; none takes A14, the per-phase w or A17.
- **The baselines are re-run, not reused from H4 (E-410 (8)):** pairing needs the same coin keys on the same starts.
  H4-B's readings were drawn on H4's registered coin role (`h4b_coins`, H4 section 12), at 128 seed indices on every
  start, under each baseline's registered calendar and cap; this family's designs draw on a fresh coin role (section
  12) under section 4's news calendar and the shared cap. So no H4-B reading is paired with a design here, and **every
  baseline is re-run once at each size the designs are read at** (the screen, the deciding size, the re-read), on
  this family's coin role, at the same seed indices and starts as the designs. **The limits' footing, disclosed:**
  W42-R2's values (`results/w42_r2_values.csv`, E-397: the limits, delta\*, the caps and weights) were set from H4's
  baselines under their registered calendars and caps, while this family reads the baselines under the new calendar
  and cap; **E-015's condition** (a design equal to the best baseline passes the limits) is re-checked by the power
  gate on the new-calendar baselines (section 9).
- **Each baseline's runner identity** (each refusing, on the search years only; F-13 section 1's B-I1 to B-I3 adopted
  unchanged): **(B-I1)** each registered baseline's schedule equals its registered trigger-level trades on the
  trading days to 2023-12-29 by the search-year sub-hash in `results/h4_registered_constants.csv` (raw sha256
  `7c3884f5445f37be09a09dd838150d34ff468636775a24f96e894e76de1dc413`, E-287), compared exactly; **(B-I2)** the naive
  coin's offers equal H4's I-5 source, compared exactly; **(B-I3)** the runner's baseline arms, run at H4-B's own keys
  (the role `h4b_coins`, used only as H4 registers it) and at the registered calendar and cap, reproduce
  `results/h4_units_<baseline>.csv` on every 10th search-year start (offset 0) and every H4 seed index, every key of
  `wave42_r2.REQUIRED` and `net_month_12`: counts, shares and day counts exactly, a dollar key within a millionth of a
  dollar. **The job-diff test** holds each survey baseline arm's job equal to its registered job key for key but the
  two named keys (the cap, the calendar), any other difference refusing. Each has no held-out part (L-1; E-259); the
  registered rows are reported beside.
- **The measures** are `docs/MEASURES.md`'s, every one by the function that file names, each a distribution over
  start days (median, p10, p90) and over coin seeds, read on the common start set `E_h` at its horizon (MEASURES.md
  1.1). The composite's six dimensions and the seven limits are W42-R2's (`docs/plans/WAVE42_SETTING_RULE_R2.md`,
  E-296, pinned E-299, applied E-397). This search defines no measure of its own; the real-path statistics of section
  10 (b) are F-13 section 10 (b)'s definitions, adopted.
- **What is new here** against every earlier search, family and RD map: the first search of the levers built after
  F-13 was shelved -- per-phase reward-to-risk (Q-203c, E-402), the daily loss limit's election (Q-282, E-405), routing
  and state sizing (Q-203b, E-374) -- crossed with the evaluation's risk and the two triggers on record, under the
  operator's news rule with positions held through a window (E-372 (6), E-410 (7)), on the search years 2020-2023 with
  the real path read whole (E-410 (1)). **The overlap, declared:** the baselines (H4's, reproduced by B-I3); `p14`, read
  on the search years by F-15 (its section 6.4 settings, killed at K2, E-408 (2)) and by F-13's pilots and maps
  (section 2's ledger); `rl3` at `pd` with `fade`, which is exactly F-15's `pdhl` setting `ticket` with `fade` (F-15
  section 6.1: "RL3's `pd` kind is screened here only"), read on 2020-2023 by F-15's runs 1 and 2 (killed at K2,
  E-408 (2)) and by Q-213's early look (E-291) -- **both triggers enter as declared inputs labelled exposed, never
  credited as edge** (E-385 (1), E-409 (2)). F-13's 81 cells were never run (E-384 (1)); no cell here repeats a reading.

## 2. Years, the held-out read ledger and the confirmation window

- **Development:** NQ 1-minute bars 2020-01-02 to 2026-07-16 only, read through `extended/reader.py` (the one door);
  this search touches its search years only, and the reader refuses it any session of the held-out years.
- **The search years** (E-208): 2020-01-02 to 2023-12-29. The search, its lever values, volatility units, the
  resolution map, the stops, the limits, budgets and weights read these years only. Its starts and every
  sessions-left count come from the pinned search calendar, `results/search_calendar.csv` (raw sha256
  `dfd75dadb697349eea547fc88c1bb18b50828a2e60ac6496366e0e5f4da9a3ba`, E-266), through `extended/search_calendar.py`.
  **The real path reads the search years whole** (E-410 (1)): F-13 section 10 (b')'s restriction to 2020-2021 held
  2022-2023 for the trigger screen, now closed (E-409 (4)); every selection on 2020-2023, this search's and the
  screens', is charged at the sealed test (E-385 (1)).
- **The held-out years** (E-208): 2024-01-02 to 2026-07-16, never read by this search, on the pinned calendar
  `results/q82_judged_sessions.csv` (its session count and sha256 asserted by the held-out runner). "Held out" means
  **unread by the search's code and unused by any choice in this declaration** (CHARTER 3.6 (a)). They are read by
  the held-out test only, once (section 14).
- **The horizon embargo** (CHARTER 3.6 (d); MEASURES.md 1.1): a start is read at horizon h only if h sessions remain
  in its own years; a held-out start reads only held-out sessions for its outcomes; causal look-backs into the search
  years are allowed. **The longest horizon read here: 504 sessions**, D-145's horizon, for the long-run gate's
  search-year history-block reading beside (section 10); the composite's longest is 252. The strip it purges at the
  end of the search years: the last 504 sessions for the gate's reading, the last 252 for the twelve-month dimensions,
  each start's own sessions left on the pinned calendar deciding.
- **The re-baseline (H4)** reads the search years only, its runner refusing held-out sessions (CHARTER 3.6
  (e)), so it computes no held-out output and CHARTER 3.6 (e)'s sealed case cannot arise here (n-2).
- **Single use per market** (CHARTER 3.6 (c); E-221, O-1): every model is
  built, tuned and chosen on the search years only (any number of internal time splits there). No firm's search spends
  NQ's held-out years alone: they are held until every **member search** -- the one design search of each of
Topstep, My Funded Futures and Lucid with a hash row before **the membership event, the first go-row token of an NQ
design search of Topstep, My Funded Futures or Lucid** (H-1'; E-257; E-259), at most one per firm, a second hash row
for a firm before the event refused by the gatekeeper at its pin and by the reader at the go row (n2) -- has a
finalists' row or a closing row, a firm with no hash row before the event being in state (c) of
`prereg/TEMPLATE_heldout_test.md`, fixed at that moment; and every finalist across the firms is then tested in
**one joint fixed-sequence test** at the full level of the one k it spends, the one use per market. That test is
**the held-out test's declaration**, one declaration of its own (E-238): it lists every firm's finalists (each by its
search declaration's hash and finalists' row), fixes the joint order, takes the k, and is
the one family that reads NQ's held-out window, so Q-158's rule (one family per market) holds unchanged. This search's
finalists enter it through this file's finalists' row
only if this search is a member (its hash row before the membership event): **Topstep's; a member if its hash row
comes before the membership event, which no go row has yet set (no design search is pinned at this commit: F-13's
draft was shelved unpinned, E-384 (1)); the held-out test's declaration does not exist yet** and is drafted on
`prereg/TEMPLATE_heldout_test.md` once every member search is terminal. A search pinned after the membership event, or a successor of a
closed search, is never a member of this F-HT; its candidates are tested only on data this line has never read (a
later purchase), under its own k; the confirmation window (NQ from 2026-07-17) is read once, only for this F-HT's
carried designs (CW-1; E-259). **Data this line has never read** is NQ bars after the confirmation window's end, or
another underlying's bars that no declaration of this repository has read (NQ and MNQ are one underlying); never NQ's
search years, held-out years or confirmation window (CW-2; B-2; finding 7). A successor search on another underlying
first needs a new decision row and a reader rule that extends the market allow-list; until both exist, its go row is a
refused problem (F9). A member's finalists are never voided. A later search on the same bars reads NQ's held-out years
and F-HT's results as a description only, after F-HT's verdict row (reader rule 4; n4), or moves its held-out years to
data not yet read (a purchase or the operator's setup).
- **The held-out read ledger** (CHARTER 3.6 (b)). Every past read of the held-out years for this search's comparators
  and trigger families, each in RD-04's leak-clause form: **written after this reading; no figure cited**. CHARTER 3.6
  (b)'s list is the floor, E-211 added Q-132 and Q-16's paired nulls, H4's ledger is carried whole, and **F-13's
  ledger (its section 2, both tables, at the LF sha256 above) is carried whole**; this declaration adds:

  | read | what it read of 2024-2026 | for which comparator or trigger | row |
  |---|---|---|---|
  | P-16's state table, the funded dollars and the archetype 1.5 / 3 / 1 | Stage 2's U2 readings of the registered plans over the whole development window (`vendor/stage2/results/u_xfa_day_budget.csv`, D-652; the handoff's 2.5) | S4's funded dollars, S2's archetype 1.5 / 3 / 1, the baselines P-14 and P-16 | E-410 (3), (4) |
  | the evaluation's risk levels | the handoff's 2.2 and 2.5 (`vendor/stage2/results/stop_band.csv`; the asked and realised risks of the registered plans over the whole window) | S3's three levels | E-410 (3) |
  | this draft's author's read of P-16's and P-14's rows of `u_xfa_day_budget.csv` | to set S4's two dollar figures by the rule of section 3, the author read P-16's `opening_trade` rows (its asked risk and R) and its `table_leaves` rows (each leaf's share of funded days), and saw P-14's `opening_trade` rows (shares of accounts that won, lost or were paid after the opening trade) and the handoff's 2.5 table in passing; whole-window aggregates of registered plans, no figure of them used beyond S4's two declared dollar figures | S4; P-14, P-16 | Q-297 (this text) |
  | the archetypes 2 / 3 / 1 and 1.5 / 1 / 1 and 1 / 1 / 1 | none: each is a named variation of the state table's triple (E-410 (4)), chosen by the lead with the state table in view | S2 | E-410 (4) |
  | A15's and A17's built levels and setting 2's choice | none: the levels are code (E-374); setting 2 is chosen by its stated reason (section 3), no reading | A15, A17 | E-410 (5) |

  **The search-year reads before the pin** (no held-out session; listed because they were seen by those who set this
  search's rules, E-207 (2)): F-13's search-year table is carried whole, and this declaration adds:

  | read | what it read | who saw it | row |
  |---|---|---|---|
  | F-15's run 1 (`ts_choose`) | every F-15 setting on 2020-2021 at w = 1, among them `p14`'s eight settings and `pdhl`'s `ticket` with `fade` (this family's `rl3`), killed at K2 under flatten-at-window | the lead, the auditor | E-408 |
  | F-15's run 2 (`ts_rank`) | the frozen pick on 2022-2023; the short list empty | the lead, the auditor | E-409 |
  | Q-281's supply probe | trades a day, idle shares and window shares on the search years for `p14` and `p14_rl3` on three schedules, two brackets and two news rules, five accounts, no coin, no outcome | the lead | E-386 |
  | the runtime pilot `f13-pilot-r10` | one declared design's reading calls, timed, no measure (the cost rows only read by this draft) | the lead; this draft's author (the cost rows only) | E-368 |
  | Q-297a's extended cost pilot (owed) | cost rows only, one cell per new lever, no outcome statistic | the lead | E-410 (10) |

  No range of this search is drawn from a whole-window reading but those entered above: S1's range is Q-171's
  search-year reading (`results/s1_range.csv`, E-240, E-245) and the stops are read from the re-run map on the search
  years. While the ledger is not empty, **the level is printed nominal** beside the verdict (E-203 S-2's form). For
  Stage 2's baselines "held out" means unread by this search only (E-208), stated beside every comparison with them.
- **No held-out result is ever written where a later search can read it** -- not in the lever map, not in
  `results/variants.jsonl` (CHARTER 3.3 (f)). The survey's `variant_rows` refuses any variants row naming the held-out
  years (`survey.heldout_problems`), and its `read_design` refuses a held-out reading before the report is read
  (`survey._held_out_first`), each with its test (F-13's build, carried).
- **The confirmation window:** NQ from 2026-07-17 to the last session in the purchase order's stated range, never read
  from bars, recorded in the first `heldout-window: NQ 2026-07-17 to <last> -- <text>` row, which states that it
  opens the confirmation window, not a second held-out test, and governs; any later NQ or MNQ window row from
  2026-07-17 on is refused by the reader (`extended/reader.py`; n1), this repository's `_cw_problems` only a
  cross-check; the purchase and that row come before the first finalists' row of any member (C-5; finding
  5), declared now, never read until a carried design is registered, and a purchase, the operator's (section 15); it
  is read once, only for F-HT's carried designs, and a non-member search's candidates never use it (CW-1; E-259).

## 3. The lever space

- **The lever table:** `docs/plans/LEVER_TABLE_topstep50k.md` (Q-151, E-211) at blob `5c7d18b`, loaded by
  `extended/lever_space.py` (`bounds`, `check_design`), the space built by `search_space.from_lever_space` through
  this search's space factory. Every lever is a row of that table; **one row is replaced here**: A14, dropped in the
  table, is the built election (E-405), searched on and off. No range is retyped: each is read by the loader at the
  run's commit.
- **Every lever classed fixed / searched / dropped, with its value or range and its source kind.** The survey reads
  only its declared points: the 96 cells of section 6's grid, each fixing every lever at the value below but the five
  searched ones. "In plain words" is the line for the operator.

  | lever | layer | in plain words | fixed / searched / dropped | value or range | unit | source kind and source |
  |---|---|---|---|---|---|---|
  | T1 | trigger | which trigger the design trades | **searched, 2 levels** | `p14`: P-14's breakout in every session of the schedule; `rl3`: RL3's tickets in NY AM (kind `pd`, rule `fade`, cutoff 14:30 CT) with `p14` in the other four sessions -- F-13's central `rl3` setting, its probe 7 ("T1 `rl3` in NY AM ... the other components unchanged") | categorical | declared: E-410 (2), E-409 (4); F-13 sections 3, 6 |
  | T2 | trigger | which sessions are traded | **fixed** | all five: `evening`, `asia`, `london`, `ny_am`, `ny_pm`, anchored per date | a session | declared: P-16's window `all` (Stage 2 D-525 (3)) and the naive coin's (H4 section 7); E-410 (6) |
  | T2b | trigger | where the New York morning ends | fixed | noon New York, `lever_space.ny_boundary` | a time | declared: E-261 |
  | T3 | trigger | the offer window inside a session | fixed | each session's whole window as the re-run map reads it (the head's item 8), F-13's rule (its T3 row) | marks after the session start | arithmetic: `trading_hours` |
  | T4 | trigger | minutes from alert to order, by hand | **fixed at 5**; 3 and 2 counted probes on every finalist, adopted only by section 6's rule; never below 2 | 5, 3, 2 for `p14`; `rl3` latency-free | minutes | declared: E-202 (2)(c), E-372 (4) |
  | T5 | trigger | market or limit entry | fixed | `market` for `p14`; `rl3` its own resting pair (one-cancels-other) | order type | declared: F-13 (its T5 row) |
  | T6 | trigger | how long a limit works | fixed | the table's T6; `rl3`'s tickets work to the cutoff | minutes | declared: F-04 6.1 |
  | T7 | trigger | admit a trade by a forecast of its resolution | held at `off` | `off` (`survey_route.T7_MAPPED`) | -- | F-13 (its T7 row) |
  | T8 | trigger | which side a trade takes | fixed | the coin in the evaluation; in the playbook `p14` `with_breakout`, `rl3` `fade` (`trigger_sides.RULES`) | side rule | declared: CHARTER 3.5, E-221 O-4 |
  | S1 | trade shape | the stop's width, a multiple k of the trailing range | **fixed per session**, one k for every cell | k_s at the unit coordinate 3/6 (F-13's central level) of session s's feasible span [its box's low end, min(its box's high end, k\*_s(w_ref,s))], w_ref,s = min(3, w_max,s): 3 the largest w any archetype asks, so a stop resolved at it is resolved at every phase's w (k\*(w) is non-increasing in w, F-13 section 3); the box `results/s1_range.csv` (raw sha256 `a9fb2b6ff616de4c9b1036ee016774313c684e6a7d8d4e26dbe04f9525feffe6`, E-240, E-245), k\* and w_max from the re-run map (the head's item 8); a session with no feasible k at any w is held off, every cell read as its feasible part and so labelled | multiple of `trail20_range_pts` | a search-year reading (Q-171; the map, Q-264) |
  | S2 | trade shape | the reward-to-risk in each phase: the evaluation, the funded opening trade, the funded trades after it | **searched, 4 archetypes** (never a full cross, E-385 (2)) | `flat` 1 / 1 / 1; `table` 1.5 / 3 / 1 (P-14's and P-16's state table, the handoff's 2.5); `wide_eval` 2 / 3 / 1; `flat_open` 1.5 / 1 / 1 -- each w a point of RD-05 2.6's grid (`modes_terms.grid_w`), through `survey_route.PhaseW` (the opening the trade at exactly the funded start balance; a Back2Funded reactivation begins a new opening, E-402 (2) m-4) | ratio | declared: E-410 (4); E-402 |
  | S3 | trade shape | the dollars asked to risk on an evaluation trade | **searched, 3 levels** | $1,000, $1,500, $2,000, an asked risk: contracts from the stop by the registered sizing, cut to whole micros, the allowance and the room (D-313, D-117), so the realised risk is at most the asked; nothing below $1,000, the low-dollar zone where stops under the cost floor lose to costs (E-384 (1), E-410 (3)); **F-13 round 4's risk bound is dropped for this family** (its cap micros x tick value x s_ref): the levels are dollar figures on record, not unit coordinates of a span | dollars at the stop | declared: E-410 (3); the handoff's 2.2 and 2.5 (`stop_band.csv`, `u_xfa_day_budget.csv`) |
  | S4 | trade shape | the dollars asked to risk on a funded trade | **fixed per phase** (the head's item 3) | the funded opening: P-16's `opening_trade` asked risk (`policy_risk_p50` of P-16's `verdict` rows, $2,000); after the opening, and on a paid account: the dollar figure of P-16's modal `funded` leaf of `table_leaves` other than the opening's, and of its modal `paid` leaf, both $250 (`tests/test_combined_survey_draft.py` recomputes the three from the file); an asked risk, as S3's | dollars at the stop | declared: E-410 (3); `vendor/stage2/results/u_xfa_day_budget.csv` (D-652) |
  | S5 | trade shape | micros only, or minis and micros | held at `mixed` | `mixed` | -- | F-13 (its S5 row), E-315 (2) |
  | S6 | trade shape | a time stop | dropped | none: CHARTER 4 | -- | declared |
  | S7 | trade shape | moving the stop to breakeven | dropped | off for every design (the baselines keep theirs) | -- | `prohibited_strategy_auto_breakeven_sim_fills` |
  | S8 | trade shape | partial exits, scaling in | dropped | none | -- | F-04 6.1 |
  | S9 | trade shape | contracts | derived | from the stop and the phase's asked risk by `TierSizedDraw` under the registered sizing, A17's cut where on | -- | arithmetic |
  | A1, A2 | account policy | steady or flip sizing | held at `steady` | `steady` | -- | F-13 (its A1, A2 rows) |
  | A3 | account policy | how many trades an account takes a day | fixed | `one` (required by the per-phase w, E-402 (2) m-6) | -- | the operator's rule, E-372 (5) |
  | A4 | account policy | standard or no-activation-fee pricing | fixed | `standard` | -- | F-13 (its A4 row) |
  | A5 | account policy | the payout path | fixed | `standard` | -- | F-13 (its A5 row) |
  | A6, A7 | account policy | funded seats, evaluations at once | fixed | five each inside the shared cap of five live accounts | accounts | the operator's ruling, E-372 (5); `max_active_funded_accounts` |
  | A8 | account policy | keep buying while a pass waits | fixed | `off` (inert under the cap) | -- | F-13 (its A8 row) |
  | A9 | account policy | how long a passed account may wait | fixed (two readings) | `exp_none` deciding, `exp_30` beside | -- | F-13 (its A9 row) |
  | A10 | account policy | what happens after a failed evaluation | fixed | `replace` | -- | F-13 (its A10 row) |
  | A11 | account policy | evaluation purchases a month | fixed | 20 (the range's top, P-14's) | purchases | F-13 (its A11 row); Stage 2 D-501 |
  | A12 | account policy | Back2Funded reactivations | fixed | zero | -- | F-13 (its A12 row) |
  | A13 | account policy | resets | dropped | none | -- | F-13 (its A13 row) |
  | A14 | account policy | the $1,000 daily loss limit chosen at checkout | **searched, 2 levels** | `off`; `elected` (`dll_election.LEVELS`): the limit on every evaluation and funded account, both payout caps doubled, a day at the limit not a failure | categorical | verified: `dll_offer_status`, `dll_amount_50k` (E-405) |
  | A15, A17 | account policy | which account takes the next trade; how its size moves with the account's state | **searched jointly, 2 settings** | **setting 1** (P-16's own): A15 `longest_waiting`, A17 `none` -- the registered routing (D-318's `able`) and the registered sizing; **setting 2**: A15 `longest_waiting`, A17 `floor_target` (the smaller of the floor's and the target's cut, `lever_space.state_risk`) | categorical | built: E-374 (Q-203b), E-405 (3); declared: E-410 (5) |
  | A16 | account policy | the signal mix's assignment | fixed | `dealt` | -- | E-261 |
  | A18 | account policy | when the first payout is asked | fixed | `elig` | -- | F-13 (its A18 row) |
  | A19 | account policy | how much is asked | held | `max` | -- | F-13 (its A19 row) |
  | A20, A21 | account policy | request cadence; payout method | fixed | every eligible close; Aeropay | -- | RD-02 6.1, 7.1 |
  | the news rule | contract fit | what happens around a scheduled release | fixed | section 4: no entry inside a window, positions held; flatten-at-window a stress only | -- | E-372 (6), E-410 (7) |

- **Why setting 2 is `longest_waiting` with `floor_target`** (E-410 (5): one alternative named with its reason before
  any reading): (a) **one lever moved:** the routing stays P-16's, so the setting reads the state rule alone, not a
  routing and a sizing change confounded; (b) **it nests both state cuts:** `floor_target` is the smaller of A17's
  `floor` and `target` (`lever_space.state_risk`), so it holds the most protective of the built cuts, and a reading
  that favours it says the state rule helps, whichever side binds; (c) **it meets the daily loss limit:** under the
  election A17 on cuts the funded trade to the day's room, while A17 `none` keeps the registered size with the race's
  barrier at the room (E-405 (3)), so setting 2 is the setting in which the limit and the sizing agree; (d) **it is
  never above the asked risk** (A17 "never above r", the table's A17 row), so it adds no tier-1 exposure. The routing
  levels `round_robin`, `closest_to_target`, `most_room`, `funded_first` and `evaluation_first` are not read: E-385 (2)
  allows two settings. **Disclosed (E-405 (3)):** a comparison of the settings under the election includes the
  day-cut, which is part of the state rule, stated beside every such reading.
- **`pd`, resolved against the code** (E-410 (2)): `rl3`'s kind `pd` is `triggers.RL3Tickets("pd", cutoff)`
  (`extended/triggers.py`, `RL3Tickets`; `RL3_KINDS` its first kind), whose levels are `triggers.rl3_levels(kind="pd")`:
  **the prior regular session's high and low**, the bars stamped 08:30 to 14:59 CT of the previous trading day
  (`PRIOR_RTH`), void on a roll, the store's first day, an abbreviated or void prior day (`prior_void`, the void
  calendar's rules) or no prior day; the tickets published at the 08:30 CT alert from bars at or before 08:29, live from
  09:00 CT, latency-free, one-cancels-other, filling only on bars closing at or before the cutoff `walker.slot(14, 30)`
  (one of `RL3_CUTOFFS`). F-14 and F-15 name the same tickets `pdhl`'s entry `ticket` (F-15 section 6.1), so this
  family's `rl3` is F-15's `pdhl:ticket:fade`, and its exposure is entered in section 2.
- **Volatility units** (RD-04): the stop S1 as a multiple of `trail20_range_pts`, the trailing mean session range over
  the 20 prior walked sessions, read from bars closed at or before the alert (`extended/features.py`, `feature-rules`
  in full); R-10's sigma is section 5's.
- **The latency L, fixed at the reference with counted probes** (CHARTER 3.3 (g), E-202 (2)(c), E-372 (4)): five
  minutes in every cell; three and two minutes counted probes on every finalist, section 6's adoption rule, never below
  two; **the five-minute cell** reported beside every finalist and read in the held-out test, reported, not tested.
  `rl3` is latency-free (E-204): its latency cells collapse to one; a probe moves only the `p14` components.
- **Signal sources are a lever** (CHARTER 3.4): `p14` and `rl3` (T1), one source a component, the accounts dealt to
  components (A16) under the routing (A15). **Hard rule:** never opposing positions at once across accounts or firms
  (conduct tier 1); one position at a time across the firm (Stage 2 D-429).
- **Room cuts and the out-of-room rule (C-1).** S3's and S4's whole-micro room cut (D-313), A17's cut by distance to
  the floor or the target, and under the election the day's room can each size a trade to zero contracts at a positive
  room. This search searches S3, A14 and A17, so section 5's out-of-room rule applies at F-13's causal threshold (its
  section 3, `survey_replay.causal_offered`); **under the election a zero where the day's room binds ends the day,
  never the account** (`dll_election.ElectedDraw`, E-405 (1); m-1's fix, the head's item 4).
- **Combinations refused** (the table's section 4, `check_design`): those of F-13's section 3, unchanged; and, from the
  built code: A17 on under the Responsible Trading Program without the election (E-374; with it too, E-405 (4) m-2,
  the head's item 4) -- the verdict's placement is off (section 10), so no cell meets it; a per-phase w without A3
  `one`, `hold_to_own_exit` and `one_at_a_time` (E-402 (2) m-6) -- every cell holds them.
- **Fixed for every design** (the table's section 5: floors, not levers): restated by reference, never searched.

## 4. The component schedule across sessions, and the contract fit

- **Sessions in the search:** every session the firm allows -- the evening, Asia, London, NY AM and NY PM -- with
  their boundaries read from the verified `trading_hours` and the per-date anchors (E-231 (3), E-261) (**Any hour**:
  no cap on trading hours, E-202 (2)(b); workload (30) reported, and W42-R2's two workload limits `orders_max_p90` and
  `accounts_max_p90` the only workload ceilings, E-221). The overnight sessions enter under H2's row, E-231. **The
  schedule is fixed at all five** (section 3, T2): P-16's window `all`, the naive coin's, and the span of P-14's
  registered breakout events (17:00 to 14:00 CT, `triggers.P14_LAST`).
- **Each component:** one slot a session, its trigger, its window, its trade shape and its schedule across sessions;
  the router's firm-wide chain keeps one position or working order at a time across the firm (Stage 2 D-429): in a
  `rl3` cell the NY AM tickets work to their 14:30 CT cutoff inside NY PM, and a NY PM `p14` alert is skipped while a
  ticket or its position is live (F-13 section 4). A trigger that reads bars obeys `feature-rules` in full.

  | component | session and window | trigger, and when it is known | entry type | trade shape | latency L | its source row |
  |---|---|---|---|---|---|---|
  | evening | the evening window, T3 | `p14`: the first one-minute close beyond the previous completed 30-minute bar's high or low (`triggers.P14Breakout`, k = `triggers.P14_K`), known at that bar's close; the order L minutes after | market | S1's k for the session; the phase's w (S2); the phase's asked risk (S3 or S4); S5 | 5 | T1 to T5, S1 to S5 |
  | asia | Asia, T3 from 09:00 Tokyo | `p14`, as above | market | as above | 5 | as above |
  | london | London, T3 from 08:00 London | `p14`, as above | market | as above | 5 | as above |
  | ny_am | NY AM, from 09:30 New York to T2b | in a `p14` cell, `p14` as above; in a `rl3` cell, RL3's tickets at the `pd` levels (section 3), published at 08:30 CT, live from 09:00 CT, `fade` in the playbook, cutoff 14:30 CT | market; or the resting pair | as above | 5; `rl3` latency-free | as above; E-204, E-208 |
  | ny_pm | NY PM, from T2b to `trading_hours`' last new entry | `p14`, as above | market | as above | 5 | as above |

- **Triggers judged on their properties, not their accuracy:** supply, timing, resolution speed for a given shape,
  clustering, how differently timed from other components, hand-executable; each judged by what it adds to the whole
  design. **Accuracy is scored beside** (E-372 (3)): every design's real win rate, realised reward-to-risk,
  expectancy and predictive lift are read on the real path, and the finalists' order is set by the real-path
  composite (section 10 (b)); the deciding reading is unchanged.
- **The side rule** (part of every design; **ruled, E-221, O-4**). **The coin is the evaluation's device, not the
  playbook's** (section 5). In the playbook each design's side comes from **its own trigger**, held by **the
  no-harm floor** against the coin on the real path (CHARTER 3.5; E-221, E-230):
  its composite on the search years is not below the coin side's by more than the margin pinned in section 7
  (the no-harm margin), decided at the point estimate over the search-year coin role's deciding indices (section 12's
  `SEED-1`, indices 0 to 15), paired on the same fills, as O-5 rules for
  limits (E-230) -- never by a test that fails only on evidence of harm; its held-out reading is reported beside,
  never judged. **A trigger whose side fails the
  no-harm floor offers no playbook side; that design is not carried.** The floor is read on the search years,
  before the finalists' row; a failing design is removed from the finalists' list then, so the fixed sequence's order
  is never set after a held-out read (section 10 (c)). A resting trigger traded as its real order clears the same
  floor. **The playbook side rules, fixed here** (`trigger_sides.RULES`): `p14` takes `with_breakout`; `rl3` takes
  `fade` at each `pd` level. **Accounts alternate:** different accounts take different trades at different moments,
  the routing a lever of the search (A15, held at `longest_waiting` in both settings), because copying one trade to
  every account correlates their failures and defeats the fee asymmetry.
  **The one hard rule** (conduct tier 1): no two of the user's accounts or firms hold opposite positions at once --
  while any position is open a new trade takes that position's side or is skipped, and the scheduler refuses a
  same-moment opposite side (R-12: a conduct rule, not a lever; its supply cost reported with (37)). In the evaluation
  the side coin's key carries no account or firm index and **the per-start keying is kept** (section 8); that means
  only the refusal above, never that every account copies every trade.
- **The output is a playbook:** each finalist written as a one-page set of rules (triggers, side rule, the bracket and
  the asked risk per phase, the loss-limit election, routing and sizing, schedule, the news rule) with the exact alert
  format, hand-executable, by `extended/playbook.py` through the playbook part (its per-phase, election and A17 lines
  the head's item 2).
- **The news rule** (E-372 (6), E-410 (7)), for designs and baselines alike:
  - **the windows:** every window `extended/ts_news.py` builds on the search years -- each release of the calendars
    this repository holds (the BLS schedule's 08:30 and 10:00 ET releases, the FOMC statements and minutes, BEA's
    GDP and E-383's publisher calendars, `config/calendar_*_releases.csv`) and E-383's and E-387 (1)'s declared
    conservative blocks where no calendar exists -- with Topstep's Tier 1 window (`tier1_news_window_bounds`, read
    through `extended.tier1_window.load`: CPI, NFP and PPI at 07:30 CT, the FOMC decision at 13:00 CT and its press
    conference at 13:30 CT), each from the record's `before_min` minutes before the release to its `after_min` minutes
    after, never typed; **minus one rule of `ts_news`:** FOMC statement days are **not** out whole (`DayContext.fomc`
    not set for this family, the head's item 6), since E-372 (6) allows trades on news days;
  - **no entry inside a window:** no market order is sent and no resting order fills inside a window; an alert whose
    order would go in inside a window is skipped (counted by reason); a working `rl3` ticket does not fill inside a
    window -- Topstep's own rule for pending orders in its Tier 1 window (`pending_orders_fill` false), applied here
    to every window -- and may fill from the first bar after the window's end, before its cutoff;
  - **positions held:** a position open at a window's start is kept through it with its stop and target working
    (Topstep allows a position opened before its window to be kept and managed, `positions_may_be_held`; every
    position here was opened before the window, since no entry falls inside one); its exits are the race's (section 5);
  - **the closed window** 08:30 to 08:59 CT (`triggers.CLOSED_FIRST` to `CLOSED_LAST`, E-223 M-8) is read the same
    way: no entry, positions held (an interpretation of E-410 (7)'s "positions otherwise held", stated);
  - **no high-range filter**: no day, session or year is skipped for its range.
  **A departure from CHARTER 4, stated for the lead's ruling** (the head): the flatten of a position at a window's
  start (E-202 (2)(a), E-223 M-4) is the house's rule, not Topstep's, and is not applied in the deciding reading; it
  is read as a stress on the finalists only (section 6), never deciding.
- **The contract fit (CHARTER section 4), item by item:**

  | item | the search's answer |
  |---|---|
  | stops in the stop band, above the cost floor (`vendor/stage2/results/stop_band.csv`) | **one band for every cell:** the Combine row's band at Stage 2's risk, `lever_space.stop_band()` -- H4's gate band and the baselines' -- both edges inside; the route stands a day aside outside it (`below_band`, `above_band`, counted) and the gate's `stop_band` check is structurally zero. **Why not each design's own band at its risks** (F-13 round 2's `lever_space.design_band`): its funded rows at this family's funded opening risk would ask stops wider than any session's stops reach under the funded row's micro cap, so the opening's state would empty every cell's band; one band keeps the stand-aside days the same in every cell, so the cells differ only in their searched levers. The asked risk is then cut to whole micros and the allowance by the registered sizing, so the realised risk is at most the asked |
  | at least L minutes from alert to order, by hand; a resting ticket live L minutes after it is published | T4 = 5 for `p14` (3 and 2 only as counted finalist probes); `rl3`'s tickets published at 08:30 CT and live at 09:00 CT; the schedule builder refuses an order earlier than its alert plus L |
  | one position at a time per firm, five minutes flat between trades; **no two positions at once across accounts** (the operator's rule, E-372 (5)) | Stage 2 D-429's strict rule through the router and the firm path; the per-unit overlap count on the taken-trade log must be zero, refusing |
  | every trade resolving: at most 5 % reach the 15:10 CT flatten (D-212 as D-308 raised it); no time stops | the gate's resolution check (section 6) on every design, overall and in every search year, **on every phase's trades at that phase's w** (the head's item 2); under the news rule no window flattens, so the forced flatten is the 15:10 CT one; S6 dropped |
  | realised risk within 10 % on at least 90 % of trades, in its allowance-capped form (E-022 (1), E-032) | F-13's gate (its section 6: the reading's pooled share, start-clustered, `survey_parts.REALISED_Z` at `survey_parts.REALISED_ALPHA`), each trade's intention its phase's asked risk capped by the allowance and A17's cut where on; under the election the share of trades whose loss barrier is the day's room, not the stop, reported beside |
  | no entry before 07:35:00 CT on a BLS 08:30 release day; FOMC days out | **replaced, for designs and baselines alike, by the news rule above** (the head's departures); the registered calendars are read only by the identities B-I1 to B-I3 and the playbook's live alerts are the news rule's |
  | no entry and no fill inside a verified news window; a position open at its start flattened (E-202 (2)(a), E-200 R-1); limits cancelled at its start; the closed 08:30-08:59 window for every source (E-223 M-8); **the one news-flatten convention** (E-223 M-4), every source: the flatten books at the adverse extreme of the window's first bar less two ticks, or at the position's resting stop instead if that extreme reaches it (as a stop exit) -- the as-walked and as-traded readings' convention; the deciding reading takes R-10's stopped walk to the window's start | **no entry and no fill inside any window of the news rule, and inside the closed window; positions held through them; a working ticket does not fill inside a window and is not cancelled** (Topstep's pending-order rule); **the flatten and its convention (E-223 M-4) are the stress reading of section 6 only**, on the finalists and the baselines alike, beside, never deciding |
  | **conduct tier 1** (no hedging across accounts or firms, no simulator-fill exploitation, no maximum size into major news, no trade copied across accounts, nothing that conceals a pattern) | one firm; one position at a time, each trade on one account, so none is copied and no two are open at once; `overlap` `refused`, `firms` one; S7 dropped; no flip trade (A1, A2 `steady`); nothing conceals a pattern. **No maximum size into major news** (`prohibited_strategy_max_size_into_major_news`), **mechanism M3**: on a day with a declared major release -- every BLS 08:30 ET release (`vendor/stage2/data/release_days_0830_2009_2025.csv`, `vendor/stage2/data/release_days_0830_2026.csv`) at its minute, every scheduled FOMC statement (the three statement files of F-13's line) at its minute, and BEA's GDP releases (`config/calendar_bea_gdp_releases.csv`) at theirs, F-13's declared reading (its section 4) -- **a trade whose contracts would equal its account state's full maximum position size** (`combine_position_size_limit` on an evaluation, the `funded_scaling_plan` tier on a funded account; `survey_reading.news_log`'s definition) **and whose entry falls before that day's release minute stands aside**, counted by reason, so no position at full size can be held into a major release under the hold-through rule; **its check stays**: the refusing count on the taken-trade log (no position at full size open across a declared release minute, `survey_reading.news_log`, `survey.news_check`) on every path read, the stress arms included, a planted violation failing it with M3 removed (the head's item 7) |
  | conduct tier 2 modelled and off in the base case (D-289); tier 3 priced, 0 % denial in the verdict | the verdict settings `wave42.VERDICT` (0 % denial, the placement off, the Focused Trader Program off); the denial ladder beside (section 11) |
  | firm rules only verified (section 1) | every key in section 1's table through the loader, which refuses any key not `verified`, and the Tier 1 key through `tier1_window.load` only |
  | no automated or API order entry; designs for one user's own accounts | the output is a hand-executable playbook; nothing here places an order |

## 5. The zero-edge convention

- **The fill** -- its time, price and supply -- comes from the real order.
- **Direction removed:** after the fill the path is reflected about the fill price with probability one half, by the
  coin of the declared seed (for a market entry, exactly a fair coin choosing the side; for a resting entry, the
  reflection, since a coin on the resting side does not remove direction, E-203 B-1, E-204 NB-1). RL3's same-bar pair
  is one realisable case (E-204).
- **The martingale-outcome reading decides** (every deciding reading of sections 8-10, except the no-harm and
  as-traded floors, read on the real path, N-1). Each trade's outcome is redrawn at the driftless first-exit odds of
  its own bracket -- **the phase's w**, the trade's own (section 3, S2) -- keyed by the declared seed; fills, timing,
  costs and resolution stay as run.
- **The race against the nearer barrier, with its exit cost:** adopted as the template's section 5 states it, word for
  word in force through its pinned hash (E-284), as the firm path builds it (`extended/three_way_firm.py`,
  `extended/three_way_redraw.py`, E-281) and as F-13 section 5 writes it: **the loss barrier L = min(l, c - x_stop),
  fractional, never rounded** (E-237), with **c the room the engine hands the draw -- the nearer of the floor and,
  under the election, the daily loss limit's room that day** (`dll_election`, E-405 (1): L = min(l, room - e - x_stop));
  p = L / (L + g); so the clip never binds and every trade's gross expectation is exactly zero and its net exactly minus
  its costs, at every cushion and every day's room.
- **m-2 (E-210): trades open at once on one instrument are redrawn jointly, from one seeded driftless path.** **This
  search: overlap refused**, as F-13 section 5 writes it: the space fixes `overlap` at `refused` and `firms` at one,
  one position at a time across the firm holds by the strict rule, and the per-unit overlap count on the taken-trade
  log must be zero, refusing.
- **m-3 (E-210): a redrawn loss carries the run's stop-fill convention**, as the template states it, for designs and
  baselines alike; the +1 and +2 tick stresses (measure 29) add to it.
- **R-10: the redraw for a trade that ends at a time limit** -- **the house form, unreplaced**, as the template's
  section 5 states it, **with the daily loss limit's branches now live** (A14 `elected`): L_fill <= 0 where the day's
  room binds stops the day (`stopped`, `dll_election`'s `day_end`), never the account; a daily loss limit at or below
  e + max(x_stop, x_flat) is refused at construction (the verified $1,000 lies far above it, `dll_election.check_terms`);
  the out-of-room end at a zero-contract slot at the causal threshold (section 3). **The terminal-state map**
  (`three_way_redraw.EXIT_LAW`): under the news rule a news window's start ends no trade in the deciding reading, so
  its row arises only in the flatten stress (section 6), where it takes R-10's stopped walk to the window's start, as
  the template's row states. Its declared inputs, F-13 section 5's: **`EPS`** `three_way_journey.EPS` and
  **`WALK_MAX`** `three_way_journey.WALK_MAX`, cited by key as H4 declares them (U-1); **sigma** H4's volatility
  estimator (its section 7: the standard deviation of one-minute close-to-close changes, in ticks per root minute,
  over the last 60 bars closed at or before the alert, the session break's gap excluded); no breakeven move for any
  design (S7 dropped), the baselines keeping H4's move law (B-I3).
  - **Their size read before the pin:** the light synthetic experiment of the full read's m-8 (three arms: the B-2
    rule only, with the out-of-room rule, the vendored engine's handling), its result file or exploratory record cited
    in the pinning row (the head's item 14); it chooses no lever.
- **The pair rule** (`feature-rules` section 3; the Phase 0 audit's D-1, D-13), F-13 section 5's, unchanged:
  wherever a reading compares a resting entry with its reflection on the real path, a pair whose fill bar touches
  either leg's stop or target **contributes zero lift**; the pair is counted, its share reported and **capped at 5 %
  of each resting component's fills on the search years**; a design whose `rl3` component exceeds it fails the gate.
- **Beside, never credited:** the as-walked (reflected) result and its gap from the martingale-outcome result, the
  design's **path-structure edge**; the **as-traded** result (the real resting side, unreflected) with E-204's
  decomposition, as a stress.
- **The oracles** (CHARTER section 4, amended E-210): stage one's zero-edge ceilings are read on the martingale-outcome
  reading, where an output outside them is an engine error; an as-walked result outside them is the path-structure
  edge, reported beside, never "fixed"; the cost-aware oracle (the loss barrier min(l, c - x_stop), net = -(costs), no
  exit past the floor or the day's limit) runs on every audited design's trade log.

## 6. The survey, the surrogate and the rounds

*Every number here is fixed before the survey and never extended after a look.*

- **The gates read before any outcome**, per surveyed design, each refusing, in F-13 section 6's order (the table
  keys `survey_parts.TABLE_KEYS`, then the path key realised risk): supply (trades per session in every search year;
  a design with no scheduled trade in some search year fails), resolution (the unresolved share at most 5 % overall
  and in every year, D-212 as D-308 raised it, **read on every phase's trades at that phase's w**, the head's item 2),
  the stop band (section 4), the pair rule's cap (section 5), then realised risk (D-212, D-308; F-13 section 6's
  pooled, start-clustered rule, at `survey_parts.REALISED_ALPHA`). **The table gate before the campaign**
  (`extended/survey_screen.py`) and its identities S-I1 to S-I3, **one rule for a `survey_route.RouteRefused`** (a
  defect that stops the run, never a refused cell) and the zero-edge ceiling prune (`extended/survey_prune.py`, an
  exact bound, on the grid's cells only) are F-13 section 6's, adopted. A design that fails a gate is counted and its
  measures are not read.
- **The survey: the grid** (**a departure from CHARTER 3.3 (b) to (d), stated for the lead's ruling**: no
  space-filling sample, no surrogate, no rounds; E-372 (1)). **The survey size 96 designs**, the full grid of E-410
  (9): **2 x 3 x 4 x 2 x 2 = 96** -- T1 (2) x S3 (3) x the archetype (4) x A14 (2) x the A15/A17 setting (2) -- every
  other lever at its fixed value (section 3), enumerated in a declared order (T1 `p14` then `rl3`; S3 from $1,000; the
  archetypes in section 3's order; A14 `off` then `elected`; setting 1 then 2), no draw, no seed. **E-385 (2)'s
  stage-1 prune is void:** with two triggers on record, "the best 2 kept" keeps both (E-410 (9)), so this survey has
  one stage, the grid. Every cell is read at the screen size on every measure of section 1; a cell the space refuses is
  recorded and counted, never replaced. **What the grid maps:** its five searched levers at their declared levels with
  every other lever fixed, never the whole space; a region no cell reached is unknown, not judged poor.
- **The surrogate: none.** Which levers move which measures is reported beside from the grid's readings (each searched
  lever's main effect at the screen size, descriptive only, section 11).
- **The rounds: none.** Nothing is proposed after a look.
- **The sizes** (E-410 (8): F-13's declared seeds and strides; F-13 section 6, E-331 (1), inside E-326 (3)'s band),
  every index a seed index of section 12's `SEED-1` role, **the three ranges disjoint**:
  - **the screen**, every grid cell and every baseline: the seed indices **80 to 95** (16) on **every 10th start** of
    the pinned search calendar (offset 0);
  - **the deciding size**, the promoted cells and every baseline: the seed indices **0 to 15** (16) on **every 5th
    start** (offset 0);
  - **the re-read**, the candidates and every baseline: the seed indices **16 to 79** (64) on every 5th start; the
    plateau's neighbours on its first 16, **16 to 31**, and the latency probes on all 64.
  **The screen's selection never meets a deciding reading:** the screen's readings feed only the promotion; the
  candidates are ranked only among deciding-size readings; the keep rule reads only the re-read.
- **The promotion:** the **8** grid cells with the best screen composite among those passing the floors on their
  screen reading (the no-harm floor, the `not_paid_within_B` limit, the do-nothing floor, in that order, section 7) are
  read at the deciding size, counted as readings of existing cells; ties by cell id. Fewer than 8 passers promote every
  passer; none closes the search by `every-design-failed-a-gate`; a promotion whose every cell is refused at the
  deciding size closes it the same way (F-13 section 6).
- **The candidates and the keep rule** (the finalist rule; section 7's row): the floors applied on each promoted cell's
  deciding-size reading (a cell failing one recorded, never ranked); then **the top 2** by the deciding-size zero-edge
  composite, ties by cell id, are the candidates; each is re-read on the 64 re-read indices and **kept only if its
  re-read point estimate beats each baseline on the composite** (the point estimate governs; the one-sided check at
  z = `wave42.RESOLVE_Z` printed beside, never deciding), every limit's re-read point estimate is inside, the floors
  hold again, and **the plateau** accepts it. **The finalists: at most 2**, the kept candidates.
- **The plateau** (CHARTER 3.3 (e); `extended/plateau.py`'s paired re-read form, side `worse`, margin delta\*): **it
  steps the one ordered searched lever, S3**, one level up and one level down (an edge level has one), the neighbour
  the same cell at the next risk level, read on the plateau indices 16 to 31 on every 5th start, paired with the
  candidate's re-read; a neighbour holds when its z is at most **`plateau.critical_value(0.05, 2, 16)`** (k = 2, the
  most tested neighbours a cell can have); **at least 1 neighbour read and S3 holding the per-lever minimum of 1**;
  accepted when every tested neighbour read holds. **The categorical levers** (T1, the archetype, A14, the A15/A17
  setting) **are read beside, never a refusal and never re-read:** each categorical neighbour's screen reading is
  already on record (every cell is screened, on the same indices and starts as the candidate's own screen reading),
  so its paired screen difference, standard error and z are reported beside the verdict (F-13's
  `"categoricals": "beside"`), counted toward nothing. An inert neighbour counts for nothing; a lever unsteppable for
  the candidate asks no reads; **a candidate with no steppable lever holding the per-lever minimum is refused as
  unreadable** (`plateau.UNREADABLE`) -- here, one whose S3 neighbours are all refused or all inert; a candidate
  whose tested neighbour is refused by the book or fails a gate is refused (F-13 section 7's rules, adopted). **What it
  costs, stated:** a history peak along a categorical lever is tested by no plateau; the held-out test bounds the
  verdict.
- **The latency probes and the adoption rule** (E-372 (4)), F-13 section 6's, adopted: every finalist is read again
  with every `p14` component at **L = 3**, and at **L = 2**, each a counted cell of the role `latency:<finalist id>`,
  paired on the finalist's own re-read (indices 16 to 79, every 5th start), the design arm with its real path, the
  baselines' re-read shared. **The rule:** a shorter L is adopted against a reference only when (i) the paired
  composite difference exceeds delta\* at the point estimate **and** its one-sided check is above zero at
  z = `wave42.RESOLVE_Z`; (ii) every limit's re-read point estimate is inside; (iii) the floors hold; (iv) it beats each
  baseline at the point estimate; (v) its book and gate pass. L = 3 against L = 5, then L = 2 against the adopted one;
  the finalist carries the last adopted L, else 5; never below 2; a latency probe never reorders the finalists.
- **The stress readings, beside, never deciding on the search years:** (a) **the fill and supply stress arms**
  `worse_1` and `missed_0.1` (`three_way_journey.ArmSpec(worse_ticks=1)`, `ArmSpec(missed_q=0.10)`, exactly as H4's
  runner reads them) on every finalist at the deciding size; the held-out stress floor runs this code (section 10
  (c)); (b) **the flatten-at-window stress** (E-410 (7)): every finalist and every baseline read once at the deciding
  size under this repository's convention (a position open at a window's start flattened by E-223 M-4's rule, the
  deciding reading taking R-10's stopped walk to the window's start, FOMC days still traded), its arm keyed apart
  under the coin role; each finalist's composite, limits and gap to each baseline under it reported beside, **never a
  refusal, a rank or a keep**.
- **The protocol's horizon is 0 sessions** past its one block, which ends on 2023-12-29; each start's horizons from its
  sessions left on the pinned calendar (`survey.check_horizons`).
- **The finalist order rule:** declared here and pinned in section 7; the list pinned in the finalists' row before the
  held-out read (section 14).
- **Every design tried** is logged in `results/variants.jsonl` with its manifest (CHARTER 3.3 (f)), only by the clean
  run; **no held-out result** is written to it.
- **The reverse reading** (choose on the held-out years, judge on the search years) is not run before the held-out
  test; afterwards only as a described reading (CHARTER 3.6 (g)).
- **The parallel phases and the checkpoint** (`extended/survey_parallel.py`), F-13 section 6's, adopted: byte-identical
  at any worker count, every draw keyed by the coin role, the start and the seed index, journaled and resumable. **The
  warm start: none** (every registered plan was chosen on data reaching into 2024-2026). **The evaluator: the replay**
  (`survey_runner.DEFAULT_EVALUATOR`): the fast evaluator refuses a per-phase design and A17 by name (E-402 (1),
  E-374), so it is not an option here.
- **The cost (E-333, before any plan)** -- every term a row of `results/f13_pilot_cost_r10.csv` (raw sha256
  `e4245972392fa24b78b0a391ec43ceb452b8fc872fe0cd17f4ebf4280ae49d45`, clean run `f13-pilot-r10` of `aa12409`, E-368),
  kind `call`, a per-unit cost the row's `wall_s` over its `units`, as `scripts/f13_pilot.py`'s `project` reads it.
  **T(w) = S / w + W (w + 3) / 2**, S the sum of the phases below, W the row `world` `wall_s`; d_s, r_s, b_s the
  per-unit costs of `design:screen`, `real:screen`, `baselines:screen`; d_d, r_d, b_d those of `design:deciding`,
  `real:deciding`, `baselines:deciding` (used for the re-read too, a bound: the measured re-read rates are lower); t
  the rows `table:design` plus `prune:screen` (`wall_s`); the units u_s = 16 N(10), u_d = u_p = 16 N(5),
  u_r = 64 N(5), N(s) the ceiling of N / s, N the calendar's 1034 starts (the r10 manifest's `all_starts`):

  | phase | its seconds | the counts | hours, serial |
  |---|---|---|---|
  | the screen | G (t + u_s (d_s + r_s)) | G = 96 cells, each with its real path | 38.46 |
  | the baselines at the screen | u_s b_s | the four baselines once | 0.72 |
  | the baselines' real path | u_s b_s r_s / d_s | the four once, on the screen's units (F-13's bound) | 1.12 |
  | the deciding size | M u_d (d_d + r_d) + u_d b_d | M = 8 promoted | 7.39 |
  | the re-read | C u_r (d_d + r_d) + u_r b_d | C = 2 candidates | 11.52 |
  | the latency probes | C x 2 x (t + u_r (d_d + r_d)) | L = 3 and 2 on each finalist, each with its real path | 12.03 |
  | the plateau | C n (t + u_p d_d) + u_p b_d | n = 3: the centre and at most 2 tested neighbours | 3.05 |
  | the stress arms | C x 2 x u_d d_d | `worse_1`, `missed_0.1` | 1.10 |
  | the flatten stress | C u_d d_d + u_d b_d | the finalists and the baselines once | 1.93 |

  **The projection** (each figure computed from the file by these formulas; `tests/test_combined_survey_draft.py`
  recomputes every one and refuses a difference above 0.005 hours): S = 77.31 hours serial; **T(1) = 77.66 hours;
  T(2) = 39.10 hours**, under **the line, T(2) at most 40 hours** (E-326's 48 less a fifth, F-13's line). **The heavy
  checks before the first screen read**, each a clean run under the lock adding W (w + 3) / 2: B-I1 and B-I2 (W);
  B-I3 strided, N(10) J b_d with J = `h4_audit.H4_J`; the screen's identity, (n_I + 2)(t + u_s d_s) with n_I =
  `identity/screen_identity.py`'s `SAMPLE`; the stop-column check, (n_I + 2) t with `identity/stop_column_check.py`'s
  `SAMPLE`; the map's re-run, 5 K t with K = `resolution_range.MAP_K_POINTS`: **I(2) = 6.68 hours, and the chain
  I(2) + T(2) = 45.78 hours, under E-326's 48-hour line.** **A bound and an estimate:** the rates are one pilot
  design's (three sessions on, one w, no election, no A17, no `rl3`), and every cell here is a five-session cell with
  new levers -- so the projection is an estimate until Q-297a's rows are in (below). The survey runs in clean parts
  split by disjoint start ranges, each within the house's 8-hour cap at 2 workers (E-287, E-288 (3)); the worker count
  is E-320 (4)'s on the measured peak a worker (r10's `machine` rows), 2 while unmeasured.
- **Q-297a's measured costs (the lead fills this before the pin; a placeholder, no figure typed):** <...> (awaiting
  Q-297a, E-410 (10): its result file and raw sha256). **The rule, fixed now:** each new lever's measured per-unit
  cost ratio against the extended pilot's own control cell (the r10 design re-timed in the same run), per arm
  (design, real, baselines); a cell's per-unit rate is r10's rate times the product of its levers' ratios (the
  five-session schedule's, `rl3`'s where T1 is `rl3`, the per-phase w's where the archetype is not `flat`, the
  election's where A14 is `elected`, A17's where the setting is 2); the screen's phase summed over the 96 cells at
  their own rates, the later phases at the largest rate among the cells they can read (a bound); T(1), T(2), I(2) and
  the chain recomputed by the same formulas, and the test's figures moved to them in the pinning row's commit.
- **The staged fallback, in this order, only if Q-297a's rates put T(2) above 40 hours or the chain above 48** (E-333:
  a redesign before any escalation; each a declared option now, chosen by the arithmetic alone, never by a reading):
  **(F1) the real path from the deciding size on:** the screen reads the zero-edge arm only, and the promotion's
  no-harm floor moves to the deciding size (F-13's "not chosen" option, a build change); it saves G u_s r_s = 23.26
  hours serial (r10's rates) and puts T(2) at 27.47 hours; **what it costs:** the screen's real-path ranking beside is
  lost and a cell failing the no-harm floor can take a promotion slot; **(F2) the latency probes at the deciding size**
  (indices 0 to 15, every 5th start, in place of the re-read's 64): it saves C x 2 x (u_r - u_d)(d_d + r_d) = 9.01
  hours serial and, after F1, puts T(2) at 22.96 hours; **what it costs:** the adoption rule's power falls by the
  square root of four. **If both leave the line crossed**, the text is re-declared before its pin (a coarser screen
  stride is outside E-326 (3)'s band), and the operator hears E-326's brief only once these shortcuts are spent.
- **What each choice costs, statistically** (chosen from the cost formula alone, before any reading): the screen's MDE
  is the square root of N(5) / N(10) times the deciding size's; the keep rule's power at a true gap of delta\* against
  one baseline is Phi(delta\* sqrt(64 N(5)) / sigma), smaller by the square root of N(5) / N than at every start; 2
  candidates and a promotion of 8 give fewer chances to carry a design, each read in full; the grid sees five levers at
  their declared levels only. The build prints both MDEs and the keep rule's power at sigma = 1 and at H4-B's
  search-year sigma (W42-R2's `power`) from the pinned calendar's E_h counts at these strides, beside delta\*.

## 7. The pinning row: every input of 3.8 and 3.9, in one row, before the survey

*Every input below is set from the search years only, in one lead's row, before the survey runs; none is changed
after a search-year result except by re-declaring the search. This section is never pinned alone: the whole renamed
file is frozen by its LF sha256 at the pin (section 14). A constant cited as `wave42.<NAME>` is W42-R1's, carried
unchanged by W42-R2. Every value is cited by its key in `results/w42_r2_values.csv` (raw sha256
`9781e165e1e5840d7d5e8806dda962ec67c2df7ee2e25ede466aa92dbea8afb5`, E-397), never typed.*

| input | value | its direction or form | source (search years only) and row |
|---|---|---|---|
| **the limits**, each a floor or a ceiling, and any workload ceiling | the file's key `limits`: W42-R2's seven (`wave42_r2.LIMITS`) -- `not_paid_within_B`, `peak_oop_12_months_p90`, `first_payout_days_p50`, `orders_max_p90`, `accounts_max_p90` (the workload ceilings), `taken_mean_p10` (the supply floor), `net_month_12_p50` | each limit's direction as W42-R2 section 3.1 writes it; the point estimate governs (E-221, the lead's O-5 ruling, E-230): a design passes the limit when its point estimate is inside it, fails it when outside, never a second margin; the one-sided check's level `wave42.LIMIT_CHECK_LEVEL`, reported beside each limit, never deciding | the lead's, from H4's search-year results by W42-R2 (E-296, pinned E-299, applied once E-397); its added floor's form set after P-14's early-look figures were seen (E-296, E-299) |
| **the bankroll budgets** of measure (24) | the file's key `budgets`, B\* its `primary` | in fee units of `subscription_fee`, rounded up to the fee lattice (W42-R1 section 3) | W42-R2, E-397 |
| the **dimension** definitions, their normalisers or loadings, and their **caps** (lo, hi) with the cap margin | the six dimensions of W42-R1 section 4.1, carried by W42-R2; the caps the file's key `dimensions` (each `lo`, `hi`), by `wave42.CAP_QUANTILES` and `wave42.CAP_MARGIN` | the composite is clipped to [0, 1] (the design note's 1.3) | H4's measure-structure analysis through W42-R2, E-397 |
| **the weights** | the file's key `weights` | non-negative, summing to one | W42-R2, E-397 |
| **the composite** or **the fallback** -- **one, never both** | the file's key `form` | the fallback is P under the bankroll stop (`P_B`, MEASURES.md section 2), pinned in place of the composite, never tried after it | W42-R2, E-397 |
| **the size that matters** (O-3) and the **power target** | delta\* the file's key `delta_star`; the power target `wave42.POWER_TARGET`; the power the file's key `power` | on the composite's scale | W42-R2, E-397 |
| the **regimes** (the volatility threshold's rule) and **most years** (n_Y) with the minimum group size | F-13 section 7's row, adopted: v(t) the start's `trail20_range_pts`, v\* its median over the search-year starts of the pinned calendar, computed by the build; n_Y = all of Y_ok; n_min = 21 | (Y) every start-year group with at least n_min complete starts positive; (R) every regime likewise; a condition of stated size at least one half labelled vacuous | a rule fixed in advance on the search years (CHARTER 3.6 (f) (ii)) |
| the **finalist order rule** and the **plateau rule** (metric, radius) | **the candidates:** the floors on the deciding-size reading, then the top 2 by the deciding-size zero-edge composite, ties by cell id (section 6); **the finalists:** the candidates kept by the re-read's keep rule and the plateau; **their order, the fixed sequence's:** by **the real-path composite** of each finalist's re-read (section 10 (b)), best first, ties by the re-read zero-edge composite, then by cell id -- the declared form in which E-372 (3)'s small predictive value counts: it orders, it never keeps or refuses; **the plateau:** section 6's, S3 stepped one level each way, k = 2, `plateau.critical_value(0.05, 2, 16)`, at least 1 neighbour, the categoricals beside | the order fixed by this rule before the survey and pinned in the finalists' row before any held-out read | the survey runner (E-281), the plateau check (E-251) |
| **the gate's quantile** and the **minimum count of held-out starts** complete over its horizon | the quantile **0.05** over coin seeds; the minimum **21** held-out starts complete over D-145's horizon of 504 sessions | over coin seeds on the held-out years; the search years' history-block reading beside, as a consistency condition (CHARTER 3.8 (c); E-221, O-6) | declared here (F-13's); Stage 2 D-145 |
| the **no-harm margin** for the playbook's trigger sides (E-221) and for as-traded resting triggers (one margin for both) | **delta\***, the file's key `delta_star` | a design's trigger-side (or as-traded) composite on the search years not below its coin-side composite by more than the margin, at the point estimate over `SEED-1`'s deciding indices (`survey.no_harm`) | the lead's (E-221), ruled delta\* (E-297 (2)) |
| **the do-nothing floor** (E-255) | W42-R1's do-nothing composite and `wave42.DO_NOTHING_EPS`, carried by W42-R2; its value the file's key `null_journeys`, its `floor` | a design's search-year composite above it by more than `DO_NOTHING_EPS`, applied before ranking (on the screen reading for the promotion, on the deciding size for the candidates); the finalist's held-out composite above it by the same margin at the verdict | E-255; W42-R2, E-397 |
| **the L values** in the lever space | 5 minutes for every `p14` component in every cell; 3 and 2 counted probes on every finalist, adopted only by section 6's rule, never below 2; `rl3` latency-free | five the reference; three and two counted | E-202 (2)(c), E-372 (4) |
| the deciding bound's form, J (seed sets) and m (seeds per set), and the seed keying | **2.2 (a)**, McDiarmid's bound over every start-seed term (F-13 section 7's row, adopted); **J = `wave42.TEST_SEEDS`**; m does not arise under 2.2 (a); the keying the design note's choice 3 (section 8) | by the composite's form (section 8) | the design note's 2.2, 2.5; W42-R1 section 5.3, carried by W42-R2 |

## 8. The three-way test

The design is the three-way test's design note, `docs/plans/THREE_WAY_TEST_design.md` at `181eb44` (Q-153, merged,
E-213), in the text H3 copies (E-279). **This declaration departs from it at one point only:** its 1.6 (the joint law
for overlapping positions) is not adopted, because this search refuses overlap (section 5). F-13 section 8 is adopted
as written; in short:

- **(i) The coin-seed leg carries the level** (E-208). Each finalist and each baseline run **paired** -- the same seeds,
  the same start days, the same keying -- on the held-out years; the replicates are disjoint coin-seed sets on the
  fixed held-out history. The hypothesis, per baseline: on the held-out years the design beats it in expectation over
  coin draws. The statistic, fixed here: **the 2.2 (a) lower limit**, LB = Delta-hat - sqrt(ln(1/alpha) x (the sum of
  c_u^2 over every unit) / 2), H0 rejected when LB > 0; Delta-hat the difference, finalist less baseline, of W42-R2's
  composite as `wave42.composite_per_seed` computes it, averaged over the J seeds; c_u the sum over the dimensions d
  of 1[u in E_{h_d}] times 2 w_d / (J |E_{h_d}|) (for the fallback, 2 / (J |E_63|)); no t decides. **The level bounds
  coin luck given the held-out history; it does not bound a favourable history**: the history null's false-pass rate
  is read for that (section 9).
- **(ii) The time leg, a declared consistency condition**, not a test at the level: the difference holds in **most
  years** (n_Y, section 7) and in both volatility regimes (threshold from the search years), with start-year groups and
  regimes as the design note's 3.4 writes them; a regime absent from the held-out years is reported beside. Each
  condition's stated size, with the overlap counted, is printed beside the verdict.
- **(iii) The held-out leg:** (i) and (ii) read on the held-out years only; the runner refuses any other start or
  outcome session (a scope condition).
- **The seed keying** (the design note's 1.5, choice 3): every random element of a journey a fixed function of the coin
  field; keys of fixed length per kind; the side coin's key carries no account and no firm index; each start its own
  draws; this family's parts carry part ids of their own (the head's item 11). J fixed here (section 7) and never
  extended after the read.
- The coin-seed spread is reported: it is the user's payout variance.

## 9. Calibration and the power gate

*The deciding calibration and the power gate run after this whole file is pinned (section 14) and before the go row;
they read only what this file fixed. H3's earlier runs are design checks only.*

- **Their inputs, fixed in this file before the pin:** the seeds: **H3's deciding block, cited with its owner** -- the
  roles `h3d_histories`, `h3d_coins`, `h3d2_history_null` and `h3d3_plants` of `extended/three_way_seeds.py` (H3's
  declaration, E-279, section 15), used only as H3-D's declaration registers them (section 12's `SEED-5`); the R-10
  estimator, `EPS` and `WALK_MAX` (section 5); the deciding statistic (section 8); J and m (section 7); the plants'
  grid, the synthetic generator and its fitted parameters' source (search years only, H4 read only through W42-R2's
  output), and the replicate counts: **H3-D's, by its declaration** <...> (**the H3-D placeholder**, awaiting H3-D's
  declaration, drafted at `prereg/DRAFT_H3_three_way_deciding.md` and not pinned at this commit, and its pinning row:
  its LF sha256 cited here before this file's pin, the head's item 15). Nothing of them is chosen after a calibration
  or gate output. **E-385 (4):** H3's history null runs before any 2024-2026 reading.
- **Their outputs, pinned afterwards in E-115's calibration-plan form:** each run's result file with its manifest, and
  a record `docs/calibration/<F-NN>_calibration.md` citing those files' sha256 and the verdict, pinned by its own
  sha256 in a decision row (`tests/test_declarations_fixed.py` holds it). A failed calibration or gate is that
  record's verdict; it is never re-run with another seed. **A declaration that follows one closed by a failed
  calibration or power gate cites that record, reports it beside, and uses a fresh seed block**; a failed seed block
  is never reused. **A failed limit clause or power gate is never a free retry** (M-5 (c);
  E-258 (the lead's CHARTER 3.7 reading row)): W42-R2's limits, bankroll budgets, weights and size that matters are
  never changed for any search of the line -- every search, of any firm, whose section 7 applies W42-R2 -- after any
  calibration or gate that read them; a defect found in them goes through the failure protocol as a defect on record,
  and a corrected rule is a new rule under a new row whose searches never enter this F-HT. A successor search inherits
  them unchanged, changes only what the failure's diagnosis names, citing the record, with a fresh seed block, and
  never enters this F-HT (its candidates are tested only on data this line has never read, a later purchase, under its
  own k); every closed attempt of the line is counted and printed beside the verdict.
- **The whole pinned rule is calibrated as a whole** (E-007 (f)): the composite or the fallback, the limit checks, the
  time leg's conditions and the floors, all on the martingale-outcome reading.
- **Same-design nulls:** a design against its **antithetic twin** (every coin draw u replaced by 1 - u, for the
  reflection and the redraw alike), and the same design on two **disjoint seed sets**. The rule rejects them no more
  often than its level.
- **The history null:** distinct designs equal in expectation across histories, unequal on any one -- **the design
  note's 2.7 construction** (two components on synthetic paths carrying NQ's dependence, exchangeable under the
  generator's symmetry); the whole rule's pass rate on them across synthetic and history-block-resampled histories is
  **the history-level false-pass rate**, printed beside every verdict. History blocks are at least as long as the
  composite's longest horizon (252 sessions; 504 for the long-run gate's reading).
- **The power gate**, before the go row: the whole pass line's power at the level it assumes, **the do-nothing floor
  included: a planted design not above the floor, on the search-year deciding-size reading or at the held-out verdict
  (section 10 (c)'s two points), counts as a fail and never leaves the count** (E-255; section 7; B-1; n6)
  -- F-HT's level 0.05 / (k (k + 1)) with k = 13 next, the
  power at every k from 14 to 20 reported beside, so a re-statement at another k is a lookup, never a new run (m-e;
  K-2), and a k beyond 20 needs a re-statement run of the gate, from the go row's runner commit at the gate's pinned
  seeds -- a re-statement only, closing nothing, exit (B) citing it; without it the pass line is refused (n-c) -- on
  synthetic paths carrying NQ's dependence, with design pairs drawn from H4's baselines and from synthetic plants, at
  a planted improvement of **the size that matters** (delta\*, section 7), at the **power target**, under the horizon
  embargo. **The gate simulates the whole selection pipeline at this file's counts:** the planted design (the best
  baseline plus delta\*) among 95 synthetic cells equal to the best baseline in expectation goes through the screen at
  16 indices on every 10th start with its floors, the promotion of 8, the deciding size, the top-2 cut, the
  point-estimate keep rule on 64 re-read indices and the plateau (`plateau.check` itself, S3 stepped, k = 2, its
  neighbours planted equal to it in expectation, a true plateau; the categoricals beside), the latency adoption (each
  finalist's L = 3 and L = 2 variants planted equal to it, through section 6's rule, its false-adoption rate reported
  beside), and then the held-out pass line; **the power reported is that whole pipeline's**, per stage and in all, and
  the go row requires the power target on it. In the same run, on the same route, **a design equal to the best
  baseline on every limit passes every limit check, in the form in force, with at least the power target (E-015's
  condition), the baselines read under this family's news calendar and cap** (section 1); and **the count of held-out
  starts complete over D-145's horizon** reaches its pinned minimum. If any fails, **the search goes no further** --
  no go row, no survey: CHARTER 3.7's "the search does not pin" read on this template's order, the file closed by a
  row, its k unspent (it is assigned only at a held-out row) -- and exit (B) states the line's power from this gate.
- **The data decision** (E-007 (2); held, E-221; E-385 (1): no pre-2020 exam): more history is not added -- the
  operator held the purchase. The power gate's result is reported with the size that matters and the power; a
  purchase stays the operator's, never asked for after a failure.

## 10. The pass line

*A finalist passes, in its place in the fixed sequence, when (a), (b) and (c) all hold, every deciding reading the
martingale-outcome reading for the finalist and every baseline alike.*

- **(a) Limits** (E-221, the lead's O-5 ruling, E-230; it replaces E-207's limit wording).
  **The point estimate governs:** the finalist passes a limit when its point estimate is inside it, and
  fails it when the estimate is outside -- never a second margin; the limits carry none of their own. A one-sided
  check of crossing (the red team's B-10 form), at the level pinned in section 7, is reported beside each limit and
  never decides (section 11).
- **(b) Each baseline beaten:** the composite (or the pinned fallback) above **each** baseline's, an
  **intersection-union** test with every comparison at the full level of F-HT's k, by the calibrated coin-seed
  leg on the held-out years, the time leg's conditions met. Every comparison states the finalist's L and each
  baseline's L.
- **(c) The floors:** verified rules; **conduct tier 1** (with M3, section 4); CHARTER section 4's constraints as
  section 4 reads them, every trade resolving among them; **the do-nothing floor** (E-255; W42-R2): on the search
  years on the deciding-size reading, before ranking and before the finalists' row, a design's composite above the
  do-nothing composite by more than `DO_NOTHING_EPS` (a design not above it is no finalist), and on the held-out years
  at the verdict, the finalist's held-out composite above it by the same margin (else a fail at its place, whatever
  its test statistic, the held-out template's section 8); hand entry at least L minutes from alert to order; **the
  zero-edge long-run gate** -- the median log growth of the required bankroll over D-145's horizon (Stage 2 D-14) above
  zero at the pinned lower quantile **over coin seeds on the held-out years**, the search years' history-block reading
  beside as a consistency condition (CHARTER 3.8 (c); E-221, O-6), on the martingale-outcome reading, with fees, payout
  latency, the tier-2 consequences and D-145's tier-3 denial applied (the 0 % reading beside), on starts complete under
  the horizon embargo whose count reaches the pinned minimum; **the fill and supply stress** -- at **+1 tick** of
  worse fills (29) and with **10 % of signals missed** (28) the finalist still beats each baseline on the composite at
  the point estimate, both under the same stress, inside every limit in the form in force (the arms `worse_1` and
  `missed_0.1`, section 6, bound at the go row); **the playbook side's no-harm floor** (CHARTER 3.5; E-221, E-230):
  the trigger side's composite on the search years not below the coin side's by more than the pinned margin, read
  before the finalists' row -- a trigger whose side fails it offers no playbook side and that design is not carried;
  **the as-traded floors** for resting triggers traded as their real orders -- **the no-harm floor** on the search
  years, and **the as-traded floor** on the held-out years (the finalist's as-traded composite ahead of each
  baseline's as-walked composite at the point estimate). The no-harm and as-traded floors are read on the real path,
  with no redraw (N-1).
- **The verdict** is read on the martingale-outcome reading, at **0 % payout denial**, the Responsible Trading
  Program's placement off and the **Focused Trader Program off** (E-008 (2); E-007 (3); Stage 2 D-234, D-289). The
  level is printed **nominal** while the held-out read ledger is not empty, and **the history-level false-pass rate**
  is printed beside it.
- **O-6, ruled (E-221): option (a).** The held-out years hold only one disjoint block of D-145's horizon, so no
  history resample can be formed on them (the design note's 4.4). The gate's quantile is therefore over coin seeds on
  the held-out years, and the search years' history-block reading is read beside it as a consistency condition: it
  is printed beside the verdict, and a failure of it is reported with the verdict.
- **The fixed sequence over finalists** (CHARTER 3.7; E-203 S-1; E-221, O-1): every firm's ordered finalists enter
  the **one joint fixed-sequence test** of section 2, in the joint order by the rule fixed in
  `prereg/TEMPLATE_heldout_test.md` (M-1) -- run under the held-out test's declaration, one declaration of
  its own (E-238), which fixes the order across the firms before the held-out read -- each finalist at the full
  level of the one k, stopping at the first failure -- one k for the joint sequence. **This search's own order** is
  section 7's: by the real-path composite at the re-read.
- **The real path, scored** (E-372 (3); E-410 (1)):
  - **(a) The primary pass line is unchanged:** the zero-edge structure (sections 5 and 8), the martingale-outcome
    reading deciding; nothing pinned moves.
  - **(b) Every design and every baseline scored on the real path, beside, on 2020-2023 whole:** every grid cell and
    every baseline at the screen size, every promoted cell at the deciding size, every candidate and finalist at the
    re-read, each on its real path (`AS_TRADED`: the trigger's own sides, no redraw) beside its zero-edge reading, on
    the same units: the real-path journey measures and composite, and per trade **the real win rate, the realised
    reward-to-risk and the expectancy in R**, each **by phase** (the evaluation, the funded opening, the funded trades
    after it), and **the predictive lift, real less zero-edge, paired on the same fills** -- F-13 section 10 (b)'s
    definitions, adopted: per trade the real outcome in R less the zero-edge expectation of the same trade at its own
    fill, room and costs by section 5's law (for a trade that can reach a forced flatten, R-10's exit-state
    probabilities from sigma and T read before the fill), and the win-rate lift against P(net > 0) under that law,
    never P(target) alone; every R outcome net, the gross beside. **The real path reads the search years whole**
    (E-410 (1)): its block is 2020-01-02 to 2023-12-29, the horizon embargo at that end; F-13's 2020-2021 restriction
    and its 2022-2023 refusals are removed for this family (the head's item 10). The four baselines' real paths are
    read at each size and reported beside every design there.
  - **(c) The order:** the finalists are ordered for the fixed sequence and shown to the user by the real-path
    composite at the re-read (section 7), best first, ties by the zero-edge composite, then by cell id; the screen's
    map is shown in the same way at the screen size. It is an order, never a cut.
  - **(d) The power to see a small lift, stated** (F-13 section 10 (d), recomputed by
    `tests/test_combined_survey_draft.py`): telling a 47 % trigger from a 45 % one at 1:1 is a difference of 0.02 in
    win rate; at a one-sided level of 0.025 and a power of 0.8, with w (1 - w) at w = 0.46, it needs **4875
    independent trades for one trigger against a known value** and **9749 trades each to compare two triggers**,
    before the design effect of trades clustered by day; the real path's lift is reported with its standard error and
    this power beside, deciding nothing.

## 11. Beside, never deciding

- The denial ladder; the break-even denial rate (33); the placement on; the binding Focused Trader models.
- P by month; mean net; CVaR10; P under a bankroll limit; the effective sample size (E-007 (e)).
- The frontier over every measure and a menu under the limits; every measure of `docs/MEASURES.md`.
- The as-walked result and the path-structure edge, never credited; the as-traded stress of resting triggers.
- Per component: the share of time-limited trades and the fill-time law reading's gap from the deciding reading
  (section 5, R-10); the share of pairs the pair rule settled.
- The playbook trigger side's held-out reading (E-221, O-4; its search-year no-harm floor decides, section 10 (c));
  each limit's one-sided check of crossing, limit by limit, beside its point estimate, which decides -- the
  point estimate governs, never a second margin (E-221, E-230, O-5); the long-run gate's search-year history-block
  reading (E-221, O-6).
- The five-minute cell beside every finalist; the registered rows of the baselines; the coin-seed spread.
- Per year and per regime, each difference with its coin-noise standard error; each time-leg condition's stated size.
- **The news rule's effect:** per cell and per baseline, offers skipped inside a window by kind (Tier 1, a calendar's
  release, a declared block, the closed window), positions held through a window and their share of trades, M3's
  stand-asides; each baseline's registered offers the new calendar removes and the offers it adds; **the
  flatten-at-window stress** (section 6) on the finalists and the baselines.
- **The per-phase readings:** trades, win rate, realised reward-to-risk and the unresolved share by phase; the opening
  trade's share of funded P&L.
- **The election's readings** (E-405 (4) m-6): days stopped at the limit; the share of trades whose loss barrier was
  the day's room; the doubled cap kept across a Back2Funded reactivation (none here, A12 at zero); the reset carry; the
  unmodelled discounts; a day-bound fill failure booking nothing (E-247).
- **The state rule's readings:** under setting 2, the share of trades A17 cut and by how much, by phase, and under the
  election the day-cut's share (E-405 (3)).
- **E-409 (3)'s carried items:** offers skipped while busy, stand-aside days by reason, offers a session and the
  required trade count, per cell (the head's item 13).
- Each searched lever's main effect at the screen size, descriptive only (section 6).
- Not modelled, said wherever a scorecard appears: the user's time, taxes.

## 12. Seeds -- by role, found nowhere else

A fresh block of ten, written here and nowhere else in the repository: the guard test builds it by arithmetic.

| seed | its role: what it draws, by draw kind |
|---|---|
| 20263700 | the unit tests of this family's build, synthetic only |
| 20263701 | `SEED-0`: the survey's grid, enumerated in its declared order -- drawn by nothing (no space-filling sample) |
| 20263702 | `SEED-1`: the coin field on the search years, for every design and every baseline alike: the reflection coin, the race, R-10's stopped walk, the missed-signal draws (28) and the stress arms' keys, one draw kind each; seed indices 0 to 15 the deciding size, 16 to 79 the re-read (16 to 31 the plateau's), 80 to 95 the screen |
| 20263703 | `SEED-2`: the surrogate and the rounds -- drawn by nothing (none run) |
| 20263704 | `SEED-3`: the plateau's neighbours -- drawn by nothing (the grid steps S3 by rule); the plateau's ledger seed |
| 20263705 | `SEED-4`: the held-out test's coin field, proposed to F-HT's declaration for this search's finalists -- drawn by nothing here, disjoint from every seed drawn on the search years |
| 20263706 | `SEED-6`: spare, drawn by nothing |
| 20263707 | the real-bar identities and heavy checks before the first screen read (section 14 step 2), where they draw |
| 20263708 | Q-297a's extended cost pilot's synthetic and real-bar timing draws, if any (cost rows only) |
| 20263709 | spare, drawn by nothing |

- **`SEED-5`, the deciding calibration and the power gate,** is H3's deciding block, cited with its owner: the roles
  `h3d_histories`, `h3d_coins`, `h3d2_history_null` and `h3d3_plants` of `extended/three_way_seeds.py` (H3's
  declaration, E-279), used only as H3-D's declaration registers them (section 9).
- **Inherited seeds, used only as their owners registered them:** H4's coin role `h4b_coins` for B-I3 alone (section
  1); `survey_parts.REALISED_SIM_SEED` for the realised-risk gate's level check (F-13's build).
- Every seed an integer written here before any run, **one role each**, a block never used before in Stage 2 or here,
  **found nowhere else**, checked on 2026-12-12 by the house search with the licensed data excluded: `git log --all
  -G` with the block's eight-digit pattern bounded by non-digits over every ref of this repository, `git grep -IlwE`
  over the tree, and `grep -rIlwE --exclude-dir=.git --exclude-dir=data` over every worktree under
  `%LOCALAPPDATA%\stage2-extended-wt`, the main tree, `%LOCALAPPDATA%\stage2-extended-runs` and the other local
  checkouts (`stage2-extended-lead`, `stage2-extended-evidence`, `stage2-runs`, `stage2-wt`, `stage2-repro`,
  `stage2-extended-resume`), the vendored snapshot included: **no hit**; the prefix's arithmetic form found in no
  tracked file; the block is not a three-way block (`three_way_seeds.in_block`). `tests/test_combined_survey_draft.py`
  refuses the block in any other declaration or tracked file and folds every tracked `.py` for its arithmetic
  construction (the design note's section 7), finding it only in itself.
- **Keys of fixed length per draw kind**, passed to a counter-based generator (the design note's 1.5); other streams
  are children of a named seed, never the seed plus an offset (E-171).
- The design and every baseline read the same keys (the pairing). A seed chosen after a result is a variant.

## 13. The count

- **One k per held-out test** at **0.05 / (k (k + 1))**; the one joint fixed-sequence test of every firm's finalists
  spends one k (E-221, O-1), taken by the held-out test's declaration, one declaration of its own (E-238), not by
  this search; the confirmation spends none (CHARTER 3.7). The program's numbering continues Stage 2's
  program U (E-001): **k = 13** is the next.
- **F-HT's k is assigned at its held-out row** (E-204): the held-out test's declaration is not counted by the
  gatekeeper's k rule until that row exists. That row comes before the held-out run, so E-204's repeat clause (another
  declaration taking a k between a run and its row) cannot arise. If another declaration takes a k first, F-HT's k is
  the next free one and each finalist's place power is re-stated at the new level before the held-out run
  (a lookup in each gate's output at k = 14 to 20, section 9) (exit (B) cites it); a k beyond 20 needs a re-statement
  run of the gate, from the go row's runner commit at the gate's pinned seeds -- a re-statement only, closing nothing,
  exit (B) citing it; without it the pass line is refused (n-c). F-HT withdrawn after its held-out row still spends
  its k (E-005 (d)); **a search's withdrawal before F-HT's held-out row spends nothing** -- no search holds a k.
- **Every design tried is counted** in `results/variants.jsonl`: **k_cells** = 2 x 3 x 4 x 2 x 2 = **96** -- the
  grid's cells, each at L = 5 (the factors T1, S3, the archetype, A14 and the A15/A17 setting, in that order); **the
  bound with the latency cells**: 96 + 4 = 100, the latency cells at most 2 x 2 = 4 (at most 2 finalists, each at
  L = 3 and L = 2). The promotion, the re-read, the plateau's
  neighbours (existing grid cells) and the stress readings read existing cells and add no design; a cell the space or
  a gate refuses is counted. **E-385 (2)'s stage-1 prune is void** with two triggers (E-410 (9)), so no stage-1 cell is
  added.
- **Carried beside the count** (E-385 (1), E-409 (4)): **F-15's 124 variants** (its 62 settings at 2 brackets at w = 1,
  62 x 2 = 124, E-400; 62 distinct readings, E-408 (2)) and **F-14's 372 variants** (the same settings at 6 brackets,
  62 x 6 = 372, E-381) are
  carried into this search's count, labelled exposed, never credited; **in all 100 + 124 + 372 = 596**, the
  conservative sum (F-15's settings are F-14's at other brackets, so the distinct settings are fewer). **Beside, not
  counted as designs:** Q-213's one exploratory cell (`rl3` at `pd`, `fade`, E-291), F-13's 81 cells (never run,
  E-384 (1)) and Q-281's 24 supply configurations (no outcome, E-386).
- The program's honesty sentence: Stage 2's programs and this repository have read NQ's bars from 2020 through
  mid-2026 many times -- every registered baseline was chosen on the whole development window, `p14`'s breakout and the
  `pd` levels among Stage 2's searched families (section 2's ledger) -- so the level is printed **nominal** while the
  ledger is not empty, and the decision is carried by one confirmation on unread data (the confirmation window, a
  purchase, the operator's).

## 14. The run order -- refusals first

1. **The reads of the draft, before anything is pinned:** the scout's challenger brief (Q-150), the red team and the
   gatekeeper read the final text with section 6's Q-297a placeholder and section 9's H3-D placeholder filled in; every
   blocking finding answered. A value filled in after a read is a change: the red team checks its diff, or re-reads the
   draft if the value bears on a blocking finding. After the pin a change is a new declaration.
2. **The pin**: after the head's items 1 to 16 hold, the lead's row pins **the whole renamed file** by its LF sha256
   (the gatekeeper renames and replaces `F-XX` first, then hashes). Section 7 is never pinned alone. Q-158, the
   reader's held-out guard, is merged (E-222). **No search pins before E-258 (the lead's CHARTER 3.7 reading row)
   exists** in `DECISIONS.md`. **A search pinned after the membership event is never a member of this F-HT** (H-1';
   E-257). **At most one member search per firm** (R-1; E-259). Refusing before it: the identities on record as
   holding (`identity/stage2_identity.py`, B-I1 to B-I3, the screen's identity and the stop-column check on the built
   per-phase, election and news code, each a clean run under `run.lock`, drawing on section 12's identities role where
   it draws).
3. **The calibration and the power gate** (section 9), each from a **clean checkout** of a named commit
   (`scripts/run_clean.py`) under **run.lock**; their outputs pinned in E-115's form; the data question to the operator.
4. **The go row**, in the template's form (its section 14 step 4; the reader's `go_problems` and `go_row_present`,
   `extended/reader.py` at the run's commit), citing the calibration record's hash and naming the runner commit the
   calibration ran on -- **the survey runs on that runner commit, bound by its sha; a change to deciding code after it
   is a new declaration** (U-1); every file of section 1's deciding-files line byte-identical at HEAD and at the runner
   commit and unchanged in the working tree. The lead freezes the membership event in the row right after the first
   counted go row, as the template writes it. Under this template (E-258) CHARTER 3.7's "the search's pin", "does not
   pin" and "before any search is pinned", and CHARTER 3.8 (a)'s "a pinning row ... does not pin", each mean **this go
   row**; the reader's pin and every "newer than the pin" mean **the hash row** of step 2. A search closed by a failed
   calibration, limit clause or power gate gets a closing row in the template's form (its section 14 step 4;
   `prereg/TEMPLATE_heldout_test.md`'s closed list). Refusing at every later step: this file still hashing to its pin
   (`tests/test_declarations_fixed.py`), the go row present, a clean checkout, the run lock held -- **Refusals first**,
   each refusing.
5. **The survey** on the search years only, one clean run in parts by disjoint start ranges (section 6), from the go
   row's runner commit: the screen of 96 cells and the baselines, the promotion, the deciding size, the candidates'
   re-read, the plateau, the latency probes, the stress readings; its gates before its measures; logged; each part
   watched to its exit.
6. **The rounds:** none.
7. **The finalists' row**: the ordered finalists (section 7's order), their playbooks' rules, written as a finalists'
   list file outside `prereg/` before the row, and the row in Q-158's token form (the template's section 14 step 7),
   written before any held-out read; the scout's challenger brief and the red team on the finalists.
8. **The held-out row** (k assigned, E-204), written as soon as, after the membership event, every member search has a
   finalists' row or a closing row (H-1'; E-257; E-221, O-1), for the held-out test's declaration, drafted on
   `prereg/TEMPLATE_heldout_test.md` (M-1), with its own F-number, pin and hash; then **the held-out test**, the one
   joint fixed-sequence test, once, from a clean checkout of that row's commit; the auditor on its result.
9. **The verdict row**; a carried design's registration and the confirmation's criterion declared there.

Each run once, watched to its exit, its file written with its manifest (`extended.results.write_result`, the
declaration's id, the design count, every seed and parameter). A failed check stays on record and is diagnosed by the
failure protocol, never rerun until it passes.

**The held-out reads (E-221, O-1; E-238).** **This search carries no `Judged-block reads:` line; the held-out
test's declaration carries it.** `extended/reader.py` (Q-158, merged at E-222) honours a held-out purpose only for a
pinned declaration that names it on its own line and only after a finalists' token row for that declaration's own
hash, newer than its pin. The rules, binding whatever the code does: a held-out read is made **only after every
finalists' row and the held-out row**; the held-out years are read **once per market**, across declarations; no
`registered_design` read of them (of P-14, P-15, P-16) is made before F-HT's verdict row (L-1; E-259). Nothing of this
search reads the held-out years.

## 15. What a pass and what a fail mean; the confirmation

- **A pass:** the finalist is **carried** -- it takes a registration id, its playbook, the auditor's read; its one
  confirmation is read against **a criterion declared at its registration, before the read** (CHARTER 5 (A)): at least,
  on the martingale-outcome reading, ahead of each baseline on the composite at the point estimate and inside every
  limit in the form in force; at the point estimate, the as-traded floor read on the real path, and ahead of each
  baseline at +1 tick of worse fills.
- **A fail -- what a fail means:** the search closes (a closing row); it spends no k; nothing of it is rerun, re-tuned
  or re-chosen on the search years; a new question is a new declaration citing this one, with a fresh seed block,
  treating 2020-2023 as read; exit (B) states the line's power from the power gate. A fail says the declared grid,
  under zero edge and this news rule, did not find a design that beats every baseline inside the limits -- not that no
  such design exists.
- **The confirmation:** NQ from 2026-07-17 to the last session in the purchase order's stated range, never read from
  bars, recorded in the first `heldout-window: NQ 2026-07-17 to <last> -- <text>` row, which states that it
  opens the confirmation window, not a second held-out test, and governs; any later NQ or MNQ window row from
  2026-07-17 on is refused by the reader (`extended/reader.py`; n1), this repository's `_cw_problems` only a
  cross-check; the purchase and that row come before the first finalists' row of any member (C-5; finding 5), read
  once, only for F-HT's carried designs; a non-member search's candidates never use it (CW-1, CW-2; E-259);
  **a purchase**, the operator's.

## 16. Anything chosen after seeing results

Nothing of this search has been read: no cell, no baseline at this family's convention, no bar. The choices below were
made **before this text, after other readings on record**, and are dated against them here so that none passes as
chosen blind (E-207 (2)); anything added after this search's own reading is exploratory, reported apart,
`exploratory=True` in its manifest, recorded in its own decision row, never added to this file once pinned.

| choice | made after which reading | whose | row |
|---|---|---|---|
| the triggers `p14` and `rl3` (and no other) | F-15's runs 1 and 2 on 2020-2023 (the short list empty; both K2-killed under flatten-at-window) | the lead | E-409, E-410 (2) |
| **the news base case held through a window, the flatten a stress only** | F-15 run 1's audit: every K2 kill a news-window flatten (E-408 (3)) | the lead, on the operator's rule E-372 (6) | E-410 (7) |
| the real path on 2020-2023 whole | F-15's close (its ranking years read) | the lead | E-410 (1) |
| the risk levels $1,000, $1,500, $2,000 and nothing below | Stage 2's whole-window readings (the handoff's 2.2, 2.5) | the operator (E-384 (1)), the lead | E-410 (3) |
| the archetypes, among them P-14's and P-16's 1.5 / 3 / 1 | Stage 2's state table (D-652, whole window) | the lead | E-410 (4) |
| the funded dollars $2,000 and $250 | P-16's `u_xfa_day_budget.csv` rows (whole window; section 2's ledger) | the lead's rule; this draft's author applied it | E-410 (3) |
| setting 2 (`longest_waiting`, `floor_target`) | no reading: the built levels and E-405 (3)'s ruling | this draft (for the lead's ruling) | E-410 (5) |
| the schedule all five, k at the central level at w_ref, one stop band | no outcome reading: E-410 (6), F-13's rules, the stop band's arithmetic | this draft (for the lead's ruling) | E-410 (6) |
| the sizes and strides | the r10 pilot's cost rows only | the lead (F-13's, E-331 (1)) | E-410 (8) |

---

*Sources: `CHARTER.md` sections 2-5; `prereg/TEMPLATE_design_search.md` (E-284); `prereg/DRAFT_F-13_topstep_survey.md`
(shelved, cited by LF sha256); `docs/notes/Q297_COMPUTE_INPUTS_2026-12-12.md` (the scout's inputs); E-372, E-384,
E-385, E-402, E-405, E-408, E-409, E-410.*

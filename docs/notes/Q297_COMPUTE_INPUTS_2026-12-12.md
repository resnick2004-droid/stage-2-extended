# Q-297 compute inputs: what is on record for the E-333 multiplier arithmetic (read 2026-12-12)

Read-only research. No bars read, nothing run, nothing from 2024-01-02 on opened. Every figure below is read from a
named result file, decision row, declaration or log; the products marked "arithmetic" are my multiplication of cited
figures, not measurements. Nothing here is a trade outcome.

## Question

For the combined survey (Q-297; triggers `p14` and `rl3`), within E-385 (2)'s bounds: which runner scores a design's
journey, what is its measured unit cost, which multipliers are fixed by record, and which are not on record and so
are the lead's to decide.

## Answer in brief

1. The scoring path is F-13's survey path: `extended/survey_runner.py` (design -> job -> route -> `run_unit`), the
   screen/reading call in `extended/survey_reading.py`, the route in `extended/survey_route.py`, the replay in
   `extended/survey_replay.py` (the evaluator default is `replay`; `survey_fast.py` is the Q-238 alternative).
   A **unit = one start day x one coin-seed index** (F-13 draft section 6: "a unit a start and a seed index").
2. The only measured per-unit costs for that path are F-13's r10 pilot (`results/f13_pilot_cost_r10.csv`, rows
   `kind=call`, `per_unit_s`), plus H4-B's run logs. Neither covers per-phase w, the DLL election, A17, `rl3`, or a
   five-session schedule. A brute-force cell grid at the E-385 maxima fits well under 48 h on these figures
   (arithmetic, section 9), but the per-unit figures for the new levers are unmeasured, so a pilot is needed before
   the pin.
3. The risk levels, the archetypes, the rotation and sizing settings, the stop/k/schedule axes (absent from E-385),
   the seeds and starts, whether baselines are re-run, and the news handling are **not on record as values**: see the
   table in section 10.

## 1. The runner that scores one design's journey

- Declared by F-13's draft (shelved at E-384, not pinned) and built: `prereg/DRAFT_F-13_topstep_survey.md` section 6
  (lines 1284-1326, the cost formula and "a unit a start and a seed index" at line 1416); the survey-spec block
  (lines 1578-1600) names `T1: p14` fixed, `side_rules {"p14": "with_breakout", "rl3": "fade"}`,
  `source_params {"rl3": {"kind": "pd", "cutoff": walker.slot(14,30)}}` (line 1624-1625).
- Code: `extended/survey_runner.py` (docstring: "a survey design ... turned into the firm path's job and run through
  the route"; `RN.run_unit`), `extended/survey_reading.py` (the reading call `design_run`, `real_path`, `baseline_arms`,
  `table_keys`), `extended/survey_route.py` (levers -> `design_trades` specs; one convention with H4-B),
  `extended/survey_replay.py` (copy of `three_way_baseline.replay` through `levers_path.simulate_lockstep_path`;
  A10, A12 act inside it), `extended/survey_parallel.py` (workers, byte-identical at any worker count, checkpointed),
  `extended/survey_fast.py` (Q-238's vectorised path; `evaluator="replay"` is the default
  `survey_runner.DEFAULT_EVALUATOR`; "reads no journey until its records adapter is built under its own identity").
- Zero-edge (redraw) path = the `design` arm; real path = the `real` arm (as-traded, with the lift scoring), draft
  section 10. Baselines = the `baselines` arm.
- **Limits of the fast path on this survey:** E-402 (1): "The fast evaluator and the playbook refuse a per-phase
  design by name." E-374 (Q-203b merge row): A17 "refused ... in the fast evaluator". So per-phase R:R and A17 designs
  can run only on the replay path, whose costs are the r10 `design:*`/`real:*` rows.
- **Real-path window caveat (open):** F-13's draft section 10 (b') (lines 1895-1919) restricted every real-path
  reading to 2020-2021 until the trigger screen was pinned, because 2022-2023 was that screen's confirmation set.
  F-15 is now closed and read (E-409 (4): "2020-2023 as read"); whether the combined survey's real path may now read
  2022-2023 is a ruling not on record. It changes real-path unit counts (arithmetic below).

## 2. Measured unit costs

**F-13 pilot `f13-pilot-r10`** (E-368; clean run of aa12409; manifest git_commit and parameters read from
`results/f13_pilot_cost_r10.csv.manifest.json`: `all_starts` 1034, `screen_thin` 8, `deciding_stride` 64; one
declared pilot design; a cost measurement, no outcome). `results/f13_pilot_cost_r10.csv`, kind `call`, metric
`per_unit_s` (single pilot process, seconds of wall per unit):

| label | units in the call | per_unit_s |
|---|---|---|
| design:screen (zero-edge arm) | 272 | 0.3364 |
| real:screen | 272 | 0.5242 |
| baselines:screen | 272 | 1.5571 |
| design:deciding | 272 | 0.2993 |
| real:deciding | 272 | 0.5172 |
| baselines:deciding | 272 | 1.4978 |
| design:reread | 1088 | 0.2783 |
| real:reread | 1088 | 0.4986 |
| baselines:reread | 1088 | 1.3181 |

Same file, other terms: `call,world wall_s` 636.18 s (one world load, staggered per worker); `table:design wall_s`
10.05 s; `prune:screen wall_s` 0.015 s; `run pilot wall_s` 4570.1 s. Same pilot design (manifest parameters): three
sessions on (asia, evening, london), A3 `cap`, S3 1008.30, S4 370.28 -- so the pilot design is not a five-session
cell and not per-phase, not DLL. The draft states the consequence (line 1323): "a five-session cell may cost more a
unit".

**Peak memory a worker (E-320 (4))**: same file, kind `machine`: `peak_gb_a_worker` 3.363 (at the measured sizes),
`exploratory_not_e320_4/steady private_gb_a_worker` 2.970, `exploratory_not_e320_4/peak gb_a_worker` 3.425,
`e320_4 workers` 1.0 (the rule's count on that run's free memory: `available gb` 2.415), `cores count` 24.
(E-320 (4) text itself says 12 cores; the manifest row says 24; not reconciled here.) Baseline-run precedent: H4's
declaration was lowered from 2.5 GB to 2.0 GB after P-14's peak and the coin then exceeded 2.0 GB (E-392).

**Projections the pilot made for the full F-13 scope** (rows `projection`): `total:w1 hours` 1502.26, `total:w2 hours`
751.39 (the 768-design survey; shelved). Not relevant to a ~100-cell grid but shows the baselines dominate each
size's time (E-368: "The baselines' calls dominate each size's time").

**Earlier pilot r9** (`results/f13_pilot_cost.csv`, E-365): `peak_gb_a_worker` 3.354, `total:w2 hours` 1160.8; r10
supersedes it. E-365 (3): the redesign levers (plateau no real path, Q-238 compiled path, strides) were ranked; the
compiled baselines path (Q-274) is "held" (E-372 (1)).

**H4-B run logs** (`%LOCALAPPDATA%\stage2-extended-runs\h4-b-*.log`, 2 workers, J = 128 seeds, 4 arm-runs each,
declared E-295 (3) text, `prereg/H4_rebaseline.md` Appendix A line 272):
- `h4-b-p14-p1.log`: "H4-B p14 done in 28059.4s", starts 0..258 (259 starts) -> arithmetic: 28059.4 / (259 x 128 x 4)
  = 0.2116 s of 2-worker wall per arm-unit.
- `h4-b-coin-p1.log`: "naive_coin done in 23246.5s", starts 0..149 -> arithmetic 0.303 s likewise.
- The plan's assumed figure was 18.2 h a baseline over 2 workers (Appendix A lines 637-640), "at the three-way note's
  assumed costs, never a measurement"; the measured per-part times above are the measurement.
- Audit logs (`h4-audit2-p14.log`): sampled replay 1529 s, peak 1464 MB.

**Trigger screen (F-15) times** (not journey units): `f15-run1b.log` "booked 62 of 62 units, 58 s, peak 190 MB a
process"; run 2 wrote at 01:22:14 (log); not comparable to a journey unit.

**Q-238 fast-path bench**: E-320 (1): "about an order of magnitude faster than TB" on synthetic fixtures; "the real mix
decides the price" (E-320 (5)); no real-job measured per-unit figure on record that I found, and the path cannot be
used for per-phase or A17 designs (above). Treat as unmeasured for Q-297.

## 3. Fixed multipliers of the journey test

- **Search-year starts**: 1034 sessions, 2020-01-02..2023-12-29 (`results/search_calendar.csv`, 1034 rows;
  `results/w42_r2_values.csv` key `h4`/`search_starts`; manifest `h4_starts` 1034).
- **E_h by horizon** (`results/w42_r2_values.csv`, key `search_starts`): h=63: 972; h=126: 909; h=252: 783
  (H4 Appendix A gave ranges 932-980, 869-917, 743-791). F-13's real path would be on 2020-2021 starts only
  (draft (b')), counts not on record here.
- **Composite and limits** (E-397; `results/w42_r2_values.csv`, sha256 9781e165...): six dimensions, equal weights
  1/6 each (key `weights`): money `P_B` h=63, bankroll `peak_oop_12_months` h=252, speed `first_payout_days` h=126,
  cost `cash_to_first_pass` h=126, steady `share_months_positive` h=252, ruin `run_out` h=126 (key `dimensions`).
  Baseline composite values (key `composite`): p15 0.7138, p14 0.7038, naive_coin 0.6705, p16 0.6491; `delta_star`
  value 0.01006 (the p14-p15 gap). Seven limits (key `limits`), set by the worst baseline. Fallback = `P_B`
  (CLAUDE.md objective; MEASURES section 2).
- **Seeds**: H4 baselines J = 128 (`w42_r2_values.csv` key `seeds`; `prereg/H4_rebaseline.md` Appendix A). The held-out
  test uses `TEST_SEEDS` 1000 and `K_TEST` 13 (`constants`). For a survey's design arm the seeds are *not* fixed by
  record for Q-297: F-13's draft sized screen 16 seeds (indices 80-95) x every 10th start, deciding 16 seeds (0-15) x
  every 5th start, re-read 64 seeds (16-79) x every 5th start (draft lines 1384-1400; E-331 (1); E-326 (3) band 16-32
  seeds, stride 5-10).
- **Baselines (naive coin, P-14, P-15, P-16)**: pinned from H4-B's full run (1034 starts x 128 seeds, `off` arm) in
  `results/w42_r2_values.csv` (E-397). F-13's draft instead re-ran the four baselines "once a protocol" at the survey's
  size (`baselines:screen` 1.557 s/unit; draft lines 1306, 1892; E-368). Whether Q-297 reuses H4's pinned values or
  re-runs the baselines at its own protocol is **not on record** (the pairing/convention, MEASURES 1.1, argues for
  same starts and seeds; H4's units files are the full set).
- **Horizons read**: 63, 126, 252 for the composite; 504 for the long-run gate (draft line 659).
- **Multiple-comparison**: held-out test alpha 0.05/(k(k+1)), next k = 13 (CLAUDE.md; `constants` K_TEST 13).

## 4. Risk-per-trade levels

- E-385 (2): "risk per trade only at viable higher-dollar levels (at most 3, their source row cited in the declaration;
  no low-dollar zone)". E-384 (1): "spends nothing on low-dollar risk zones already known to underperform".
  **I found no decision row or result file that names the viable levels or the underperforming low-dollar zone.**
  The assertion is the operator's/lead's (E-384, E-385); the declaration must cite a source, and none was located.
- Closest evidence on record (Stage 2, read from the vendored handoff, not re-derived):
  `vendor/stage2/docs/HANDOFF_NEW_REPO_2026-11-15.md` lines 140-150 (the table's risk: evaluation $1,500 / 37 micros /
  widest stop 82 ticks; funded below $2,000 profit $1,000; funded at or above $2,000 $300; stops under 45 ticks eaten
  by costs), lines 167-172 (evaluation asks $2,000 fresh, realised about $1,000 for P-14 and $1,500 for P-16; funded
  opening asks $2,000 realised $1,000-1,500; later funded $250-$500), line 154 (1:1 at $1,500 passes 16/49), line 190
  ("one $1,500 1:1 setup a day passes an evaluation as often as any frequency").
  `docs/reviews/NARROWED_SURVEY_SCOUT_2026-12-07.md` lines 81-83 restates these as S3/S4 rows.
- F-13's S3 axis was not a dollar list: S3 at the midpoints of the thirds (unit coordinates 1/6, 3/6, 5/6) of
  [one-micro floor, the stop-carried bound min(room, cap_micros x tick x s_ref)], S4 tied at the same coordinate
  (draft lines 815-816, 1020-1022, 1580-1582). The stop-carried bound depends on s_ref (the median smallest stop,
  `results/s1_range.csv`), so dollar values are not typed on record. The pilot design in
  `results/f13_pilot_cost_r10.csv.manifest.json` had S3 = 1008.30, S4 = 370.28 (one grid-like point, not a ruling).
- Candidate three levels the declaration could cite (lead's decision): evaluation risk near $1,000 / $1,500 / $2,000
  (the handoff's realised and asked figures above), funded tied per the handoff's table. Their "viable" source must be
  the cited handoff rows, since no E-row names them.

## 5. Per-phase R:R archetypes

- Built: Q-203c, E-402 (merged 90e09b1): a w for the evaluation, the funded opening trade, and the funded trades
  after it; one w for every phase reproduces master byte for byte. `phase_w` reaches the route only when a survey
  wires it (E-402 (2): "nothing passes `phase_w`" today; m-1 `point_id` keys on the design dict, which lacks
  `phase_w`: carried as Q-282's first items, merged by E-405 (4): m-1..m-6 of Q-203c fixed, per E-405 header).
- **No named archetype list is on record.** The only reference triple: `docs/briefs/Q-203b_2026-12-07.md` line 18
  (item 3): "with Stage 1's phases as the reference: about 1.5R, 3R, 1R, handoff 2.5", i.e. evaluation about 1.5, funded
  opening about 3, funded after about 1 (Stage 2 D-652, solved at an edge of -0.05, so Stage 2's table "does not
  carry" at zero edge: NARROWED_SURVEY_SCOUT line 81). Handoff 2.5 / 2.7 give where a win is worth most (the funded
  opening trade).
- F-13's own S2 was one w per design, grid levels 1/6, 3/6, 5/6 of [S2 low end, least `w_max` of the on sessions]
  (draft lines 1020-1021); `modes_terms.grid_w` is the declared RD-05 grid (`extended/modes_terms.py:95`).
- F-15 used w = 1 only (F-15 section 5: "the target w = 1", 2 brackets; the brackets' k_1, k_2). F-14's brackets and
  w grid: F-14 section 5/6 (six brackets, 48 variants for p14 = 8 settings x 6 brackets, line 465); the F-14 w grid
  as written is not needed beyond that.
- Constraints on any archetype (E-402 (2) m-6): a per-phase design requires `hold_to_own_exit` and `one_at_a_time`;
  `phase_w` per phase must also pass the k*(w) resolution ceiling per lever session (E-406 (4); `lever_ceilings`).
  Four archetypes would need four w triples declared; **not on record**.

## 6. Rotation and sizing

- Account rule (CHARTER/E-372 (5)): five accounts in all, evaluations and funded together; one trade per account per
  day (A3 `one`); no two positions open at once across accounts; accounts alternate (E-221).
- Rotation = A15 routing. Built levels (E-374, Q-203b merge): `longest_waiting` (base), `round_robin`,
  `closest_to_target`, `most_room`, `funded_first`, `evaluation_first`; `by_component` and `value_map` refused.
  (`extended/router.py:66` `ROTATIONS = ("longest_waiting", "round_robin", "by_component")` is the older Wave-3.3
  router; the survey path's A15 runs on the vendored `TradeRouter`.)
- Sizing = A17 state rule: `none`, `floor`, `target`, `floor_target` (`docs/plans/LEVER_TABLE_topstep50k.md` line 98;
  `extended/lever_space.py:804` `state_risk`). Constraints: A17 refused under RTP without the election, on the
  baseline-mode replay, in the fast evaluator and on the playbook size line (E-374; E-405 (4) m-2); under the DLL
  election A17 on cuts the funded trade to the day's room, A17 `none` does not (E-405 (3)).
- **Which 2 settings is not on record.** Candidates from the record: rotation {longest_waiting (base, registered
  baselines), one of closest_to_target / most_room}, sizing {none, floor_target}. The base for every baseline is
  longest_waiting / none (H4 convention).
- Supply bearing on this: `results/supply_probe.csv` (E-386; exploratory, search years, `accounts` 5, 24
  configurations, news_rule `operator` primary and `library`, schedules `ny_am`, `ny_am_pm`, `all_five`, sources `p14`
  and `p14_rl3`, brackets `k_mid_w1`, `k_mid_w2`): measures `trades_per_day`, `idle_share`, `idle_news_share` etc. An
  input to the rotation/sizing choice per E-386 (1); I did not tabulate it.

## 7. p14 and rl3

- `p14`: `extended/triggers.py:386` `P14Breakout` (latency L, entry market/limit, `first`/`last` alert slots, `k` =
  `P14_K` = 30); F-14 section 6.4 (lines 398-408): "Stage 2's `brk30`: the first one-minute close above, or below,
  the previous completed 30-minute bar's high, or low, aligned from 17:00 ... events to 14:00 CT"; axes side
  {with, against}, entry {market, limit}, span {day, registered}: 8 settings. Stage 2's registered P-14 = A4 `brk` k = 30
  (F-14 ledger line 162).
- `rl3`: `extended/triggers.py:558` `RL3Tickets(kind, cutoff)`: tickets frozen from bars at or before 08:29, live from
  09:00, one-cancels-other within a kind, latency-free; F-14 section 6.5 (lines 410-422): kinds {on, pdc, rn100}
  (`pd` is `pdhl`'s ticket in F-14), rules {fade, break}, 6 settings; the cutoff is RL3's rule 7.2 (latest of 14:30..10:00
  CT passing K2 on the choice years).
- **Declared central settings on record** (F-13's, which E-385/F-14 section 13 say the survey keeps "as declared"):
  `p14`: side `with_breakout`, entry `market`, L = 5; `rl3`: level kind `pd`, rule `fade`, cutoff 14:30 CT, "fixed, not
  searched" (draft line 1076; spec block lines 1624-1625; supply probe manifest: `p14 {entry market, latency 5}`,
  `rl3 {kind pd, cutoff_slot 1290, sessions [ny_am]}`). Note the tension: F-14/F-15 treat `pd` as `pdhl`'s ticket and
  screened `rl3` at kinds on/pdc/rn100, so the survey's `rl3` central setting (pd/fade/14:30, the RL3 draft's base
  cell, early-look cell `results/early_look_rl3_pd_fade.csv`) is F-13's declaration, not F-14/F-15's.
- F-15 run 1 recorded (E-408 (2)): "pdhl, vwap, sweep, p14, rl3 and gap close at K2 (three also at K1)"; (3): "every
  K2 kill is a news-window flatten -- this repository's flatten-at-window convention (E-223 M-4), the lead's default
  window and E-383/E-387's blanket blocks, none a firm rule". F-15 run 2: no frozen pick for `p14` or `rl3` ("had no
  frozen pick and stay in the survey as declared there", E-409 (2)). Both are K2 failures at w = 1 under
  flatten-at-window: relevant to news handling (section 8).
- F-15's 124 variants count into the survey's count (E-409 (4)); F-14's 372 carry (E-385 (1)); the survey's cell count
  is added on top (CHARTER: count every cell).

## 8. News handling options on record

1. **Flatten at the window** (E-223 M-4: flatten "at the adverse extreme of the window's first bar less two ticks", the
   as-walked convention; F-15 section 5 line 230/430 and the lead's default 5-minute window): the F-13/F-15 convention.
   It caused every K2 kill in F-15 run 1 (E-408 (3)).
2. **Operator's rule (no entry in the window, positions held through it)**: E-372 (6): "trades are allowed on news
   days, never inside the verified Tier 1 window (Topstep, articles 13613539 and 18515544, read 2026-12-06) and never
   within 5 minutes of any scheduled release (the lead's default)". The supply probe's `operator` news rule reads it
   this way ("positions held through a window", `results/supply_probe.csv.manifest.json` `operator_news.rule`;
   library-only measure `flatten_window_share`).
3. **Block the day**: E-383 (a)-(d) and E-387 (1): publisher-calendar files (`config/calendar_<slug>_releases.csv`,
   11 files; E-383), the conservative blocks where no calendar exists (ISM first three business days at 10:00 ET;
   Conference Board last seven calendar days where no row; `unstated` time blocks 10:00-12:00 ET; NAR 14th to the last
   business day; EIA gas storage every Thursday at 10:30 ET with holiday-week exceptions), F-15 section 5; plus the
   closed window 08:30-08:59 every day (E-202 (2)(a), E-223 M-8) and "FOMC days out whole"/BLS-day exclusions in older
   conventions (supply probe manifest `operator_news.rule`).
4. Tier 1 window bounds key `tier1_news_window_bounds` (status `changed`, adopted E-372 (6), E-373, E-376 (1)); read
   only through `extended.tier1_window.load()`. MNQ's line was not read; treated as under the same window (F-15 line
   505).
- Which of these the combined survey uses is **not on record**: E-408 (3) and E-409 leave it to Q-297. The choice
  decides whether `p14`/`rl3` journeys resemble the K2-killed screen reading.

## 9. Arithmetic (E-333 step 0), from the cited per-unit costs

All arithmetic, assuming the replay evaluator, one pilot-like design's per-unit costs, and F-13's draft sizes
(16 seeds; stride 10 screen, stride 5 deciding; 64 seeds re-read). N(10) = ceil(1034/10) = 104, N(5) = ceil(1034/5) = 207.

- u_s = 16 x 104 = 1,664; u_d = 16 x 207 = 3,312; u_r = 64 x 207 = 13,248.
- Per design at the screen size: zero-edge 1,664 x 0.3364 = about 560 s; real path (an upper bound if 2020-2021 only)
  1,664 x 0.5242 = about 872 s; together about 1,432 s (0.40 h serial).
- Baselines once at the screen size: 1,664 x 1.5571 = about 2,591 s (0.72 h serial), only if re-run; zero if H4's pinned
  values are reused.
- Per design at the deciding size: 3,312 x (0.2993 + 0.5172) = about 2,704 s (0.75 h).
- One finalist re-read: 13,248 x (0.2993 + 0.5172) = about 10,817 s (3.0 h; the measured re-read rates are lower).
- Cell count at E-385's maxima: stage 1 = 2 triggers x 1 central setting = 2 cells ("the best 2 kept" keeps both:
  pruning is vacuous with two triggers); stage 2 = 2 triggers x 4 archetypes x 3 risk levels x 2 DLL x 2 rotation/sizing
  = 96 cells (E-385 (2) wording). Total 98 cells.
- Screen of 96 cells at the F-13 screen size: 96 x 1,432 = about 137,000 s = about 38 h serial = about 19 h on 2 workers
  (E-326's cap) plus one world load a worker (636 s). Adding deciding-size reads of a promoted 8: 8 x 2,704 = about 6 h
  serial; re-read of 2 finalists about 6 h serial. Chain at most about 50 h serial, about 25-30 h on 2 workers --
  below 48 h wall *if* per-unit costs hold. `survey_parallel.py` takes `--workers`; at the pilot's 3.4 GB a worker and
  1.2-2.4 GB free memory the E-320 (4) count was 1 (pilot rows `machine e320_4 workers` 1.0), so 2 workers rests on
  E-326's pinned count, not a measured one.
- Unmeasured cost multipliers on this arithmetic: five-session schedules, per-phase w (a table lookup per funded trade,
  E-402 (1)), the DLL day-room cut (E-405), A17 (E-374), `rl3` resting tickets, two accounts-per-day variants of routing;
  the pilot design is none of these. A short measured pilot of one cell per lever family is the missing figure.
- Memory: 3.36 GB a worker (r10 `machine peak`), H4's 2.0 GB declaration; the machine has 16 GB (CLAUDE.md).

## 10. Table: each multiplier

| multiplier | value or candidate values | source | cost per unit if measured | on record? |
|---|---|---|---|---|
| Starts (search years, 2020-01-02..2023-12-29) | 1034; E_h 972 / 909 / 783 at h = 63 / 126 / 252 | `results/search_calendar.csv`; `w42_r2_values.csv` `search_starts` | n/a | yes |
| Real-path window | 2020-2021 only (F-13 (b')) or 2020-2023 | draft section 10 (b'); E-409 (4) | real path 0.5242 s/unit (r10) | **no: lead rules** |
| Start stride (screen / deciding) | 10 / 5 (F-13), band 5-10 | draft 1384-1400; E-326 (3) | n/a | proposed only |
| Coin seeds a design (screen / deciding / re-read) | 16 / 16 / 64 (F-13); baselines 128 (H4) | draft 1384-1400; `w42_r2_values.csv` `seeds` | design 0.3364 s/unit | **no for Q-297** |
| Baselines | naive coin, P-14, P-15, P-16; reuse H4's pinned or re-run | E-397; draft line 1306 | 1.5571 s/unit screen | **no (reuse vs re-run)** |
| Composite and limits | six dimensions, weight 1/6, 7 limits, fallback `P_B` | E-397; `w42_r2_values.csv` | n/a | yes |
| Triggers | `p14`, `rl3` (F-15 short list empty) | E-409; E-385 (2) | rl3 unmeasured | yes |
| Trigger central setting | p14 with_breakout/market/L5; rl3 pd/fade/14:30 | F-13 draft 1076, 1624-1625; supply probe manifest | n/a | yes (F-13's; tension with F-14/F-15 noted) |
| Risk per trade, at most 3 levels | e.g. about $1,000 / $1,500 / $2,000 evaluation (handoff figures) | handoff 2.2, 2.5; E-385 (2) | no per-level cost; S3 changes sizes not units | **levels and "low-dollar underperforms" source: not on record** |
| Per-phase R:R archetypes, at most 4 | only reference triple about 1.5 / 3 / 1 (evaluation / funded opening / after) | Q-203b brief line 18; E-402 | per-phase unmeasured | **names and values: not on record** |
| Daily loss limit | on / off (2) | E-405 | DLL unmeasured | yes (count) |
| Rotation x sizing, at most 2 settings | A15 levels and A17 levels built (lists above) | E-374; LEVER_TABLE rows A15, A17 | A17 unmeasured | **which 2: not on record** |
| Stop width S1 / k, w within archetype, session schedule | F-13 grid had schedule 3 x k 3 x w 3 x risk 3 | draft spec block 1578-1583 | five-session cell costlier (line 1323) | **E-385 silent; lead must fix central values** |
| Latency | 5 min fixed; 3 and 2 as counted probes | E-372 (4); draft line 1374-ish (E-374 (4)) | probes at the reread cost | yes (probe counts not set) |
| Accounts | five (evaluations and funded together), one trade per account per day | E-372 (5) | folded into the unit | yes |
| Horizons | 63 / 126 / 252 composite, 504 long-run | `w42_r2_values.csv` dimensions; draft 659 | folded into the unit | yes |
| Firms | Topstep $50K only first | CLAUDE.md; task text | n/a | yes |
| News handling | flatten-at-window, hold-through, block-the-day | section 8 | n/a | **no: Q-297 declares (E-408 (3))** |
| Workers | 2 (E-326); E-320 (4) count 1 at pilot memory | E-326; r10 `machine` rows | peak 3.36 GB | declared, partially |
| Cell count | at most 96 + 2 (arithmetic) | E-385 (2) | about 0.40 h serial a screened design | derived |
| Held-out k | next 13; TEST_SEEDS 1000 | CLAUDE.md; `w42_r2_values.csv` constants | n/a | yes |

## 11. Open items for the lead

1. The source and the three risk levels; cite the handoff rows or a result file; no row names "the zone known to
   underperform".
2. The four archetypes (w triples), fitted to the funded opening (handoff 2.7) and the 1.5 / 3 / 1 reference.
3. Rotation and sizing: which 2 settings (A15 and A17 levels); note A17 interacts with the DLL (E-405 (3)).
4. Central settings for the levers E-385 omits (schedule, S1/k, base w, A3..A12 fixed list); with two triggers the
   "best 2 kept" stage-1 prune does nothing.
5. Seeds, stride and sizes for Q-297; baselines reused or re-run; real path window (2020-2021 vs 2020-2023).
6. News handling: flatten (the F-15 K2 cause) or operator's hold-through or day blocks; `p14`/`rl3` killed at K2 under
   flatten at w = 1 (E-408 (3)).
7. A measured pilot of per-unit cost for per-phase, DLL, A17 and `rl3` cells before the cost arithmetic is pinned.
8. Reconcile the core count (E-320 (4) says 12; r10 manifest says 24) when setting the worker count.

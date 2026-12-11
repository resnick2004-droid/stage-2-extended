# Red-team review: the F-15 build (Q-296 build round), wt/wt-features at 6dde0df

Target: `git diff 874d4b2..wt/wt-features` (18 files), against `prereg/F-15_trigger_screen_w1.md` (pinned, E-400,
LF sha256 984396bb...a18d2) sections 9, 11, 12, 14, 17 and 17a, and the brief `docs/briefs/Q-296-build_2026-12-11.md`.
I read the branch's code and tests and ignored the brief's framing of the builder's departures: I judged each one
against the pinned file.

## Verdict: **stands with readings**

I found no blocking finding. e_bal, its influence values and max(SE_s, SE_w) match section 9 term for term. W4 and
mutations (v) and (vi) match section 17. A scratch check (below) shows that (v) and (vi) have real teeth in W4. The
calibration gate runs before any grant or bar and refuses the records it should. Seeds come only from section 14's
block. No new code path reads a held-out session or a bar after its alert.

The findings below are minor. Each is a reading, a test-quality point, or a condition to record at the merge. None
changes a declared rule or a number the screen decides on. m-1 and m-2 are the gate's defence in depth. The builder's
gate does exactly what 17a declares. The holes are in what 17a declares, so their remedies are recommendations, not
corrections.

## Findings

### m-1 (minor): run 1's `gate=` hook can bypass stage 0, and no later stage catches the bypass

- **Where:** `extended/ts_runner.py:687`: `calibration = (gate or check_calibration)()`. `run2` (line 795 on) and
  `extended/ts_freeze.py` never read run 1's manifest `calibration` field again.
- **Evidence:**
  - Production cannot reach run 1 today. The script's `run1` command raises `ProductionStub.WHY`, and the
    production door refuses every read until Q-294b.
  - The default is `check_calibration`, and `tests/test_ts_runner.py:212` asserts that the keyword default is
    `None`.
  - Once Q-294b wires run 1, though, any caller passing `gate=lambda: {}` runs stage A and B with no calibration on
    record. The bypass is visible only as a dict in run 1's manifest. Run 2's refusals (a) to (e) and the freeze row
    do not check that dict.
- **Failure it allows:** a run 1 file made without a passed F-15 calibration goes through the freeze and run 2
  unrefused. That is section 11's stage 0 and section 16's refusal skipped by a single keyword argument.
- **Remedy:**
  - Run 2, and the lead's freeze-row check, re-run `check_calibration` and refuse unless run 1's manifest
    `calibration.sha256` equals the verified record's sha256.
  - Q-294b's wiring test asserts that the script's `run1` passes no `gate`.

### m-2 (minor): the gate does not tie the record to the declared size or to the code it validated

- **Where:** `extended/ts_runner.py:641-668`.
- **Evidence:**
  - The gate checks four things: `verify_result`, `passed is True`, `prereg_id == "F-15"`, and the seed block. That
    is exactly what 17a declares.
  - It does not check four other things:
    - R = R_0 = 2,000 and R_P = 200. The script refuses other values at `scripts/ts_screen.py` main, but a record
      written by another caller would not be refused.
    - The manifest's `declaration_sha256`.
    - That the record's `git_commit` holds the same blobs as run 1's HEAD for `extended/ts_stats.py`,
      `ts_calibration.py`, `ts_book.py` and `walker.py`.
    - That `passed` agrees with the verdict recomputed from the record's own rows. The gate test's "passed" record
      is a one-row frame holding only `{"passed": true}`, and the gate accepts it.
- **Failure it allows:** if a later commit (Q-294b, say) changes `ts_stats.balanced` or the book after the
  calibration, run 1 decides on a statistic the record never calibrated, and the gate still passes.
- **Remedy (recommended):** add these four checks to `check_calibration`, with one planted record per check.

### m-3 (minor): the gap rebook books an overshoot on a resting fill's own bar, before the position existed

- **Where:** `extended/ts_runner.py:317`: `over = max(0, adv(o[j]) - S)` for any `kind == "s"` exit not booked by a
  window.
- **Evidence:**
  - On a resting stop entry's fill bar, the walker books a stop touch as a loss (F-01's rule), at `exit_slot` = the
    fill bar.
  - That bar's open is before the fill. Take a buy stop whose bar opens more than S ticks below the entry and then
    trades through it: `adv(o[j]) > S`.
  - The rebook then charges a "gap" overshoot that no real stop order could have paid. The order is placed after the
    fill, and the bar then trades down to it, so it fills at its price.
  - Market fills are unaffected, since their fill is at the bar's open. Limit entries are unaffected too, since their
    bar opens on the favourable side.
- **Failure it allows:** `gap_stops`, `gap_share` and `e_bal_gap` overstate the gap effect for `ticket` variants
  (`pdhl` ticket, `rl3`). A listed pick's "gap-sensitive" flag can then be set wrongly. The direction is
  conservative, and the flag changes no list membership or order (section 9), so this is reporting only.
- **Remedy:** leave out `j == fill_slot + 1` for resting fills, and add a hand day: a buy stop whose fill bar opened
  more than S below and touched the stop shows `gap_over == 0`.

### m-4 (minor, a condition for the merge row): section 12's remaining reporting items must precede run 1 and run 2

- **Where:** `extended/ts_runner.py:53-56` ("Not built here").
- **Evidence:**
  - These items are not built: the dollars at one MNQ and one NQ, `walk_net` beside r0, `results/variants.jsonl`,
    and the trade-level file.
  - Section 12 names all four as "Q-294b's reporting items". The builder's reading of 17a item 5's last clause, that
    they are Q-294b's, is consistent with section 12.
  - None of them decides anything, and the freeze row needs none of them. Run 1 cannot run before Q-294b in any
    case.
- **Failure it allows:** run 2 reads 2022-2023 once. If run 1 or run 2 ran before Q-294b built these items, they
  could never be produced for those years without a second ranking-year read, which section 16 forbids. The
  trade-level file matters most.
- **Remedy:** the merge row states that run 1 and run 2 wait for Q-294b's reporting items as well as its reader
  purposes, news loader and production k\*(1). Q-294b's acceptance lists all four items.

### m-5 (minor): two weak spots in the tests

- **`tests/test_ts_calibration.py:117-119`:** the "planted defects" lines are tautologies.
  `assert not (mv[2021].mean() > 40)` follows from the line before (`< -40`), and so does
  `assert not (long21 > 0.62)`. They plant nothing.
  - The real checks above them do catch an unflipped drift or lean: the 2021 move below -40 and the 2021 long
    share inside (0.22, 0.38).
  - **Remedy:** either build an unflipped W4 and show the checks refuse it, or delete the two lines and their
    comment.
- **`tests/test_ts_calibration.py:28-29`:** the docstring says "the last base 600 000". With W4 there are seven roles,
  so the last base is 700 000.
  - The ranges still do not collide: i < 100 000, and the pool's cases are at 900 000.

### m-6 (minor, reading accepted): no line in `tests/draft_ties.txt`

- **The departure:** 17a item 9 asks for a tie. The tie file accepts only `prereg/DRAFT_*.md` lines, and F-15 is
  pinned, not a draft.
- **Why it does no harm:**
  - `tests/test_ts15_draft.py` carries `pytest.mark.records`, so it runs in the full tier and in the records-only
    tier.
  - It is not quarantined.
  - It holds the seed guard of the removed `test_ts15_seed.py`, unchanged in substance, plus a tracked-file `git grep`
    for the block.
- **Remedy:** a one-line note in the merge row.

### m-7 (minor, reading accepted): "s_W is written in the calibration's record before its replicates are drawn"

The code fixes s_W and W1's spread before mu0 and the replicates are drawn, and never changes them. It logs each pilot
step's spread to the run's log as it runs. It writes the manifest only at the end. The order of decisions is what
section 17 requires, and the log beside the clean checkout is the "written before". **Remedy:** none needed. The lead
can name the log as that record in the calibration's row.

### The builder's readings (brief item (c)), each judged

- **n_eff divisor N - K:** accepted. Section 9 names no divisor. n_eff is beside only. Both forms give n_eff = N for
  independent trades with equal (side, year) counts.
- **"Beyond" strict at both barriers:**
  - For the rebook it is immaterial: an open exactly at the stop gives no overshoot.
  - For the unread flatten bar it is reporting only, and it is consistent with section 9 (d) 1 (a bar wholly beyond).
  - Accepted.
- **A window-booked stop counts as a flatten:** accepted.
  - The window's rule books it (`window_flatten_trade`), and section 12 rebooks no flatten.
  - It is counted in `unread_beyond` instead, as (d) 1 requires (the planted test covers this).
- **A non-finite e_bal_gap is flagged:** accepted. It cannot occur while e_bal is finite, since the same trades and
  cells are used.
- **Excluding a replicate excludes every statistic of it:** accepted. Section 17 writes "excluded from that world's
  rates and mean ... the calibration conditions alike". One conditioning across the declared statistic and the
  mutations is the faithful form.
- **The `gate=` hook:** see m-1.
- **The changed control in `tests/test_ts_sources.py`:** not loosened.
  - The change restricts the gap's positive-control day to days where the leaky |gap| is the larger (`a > b` in
    place of `abs(a - b)`), so the leaky source actually offers on that day and the harness cuts at its alert.
  - The honest-source invariance test (`test_shift_invariance_every_source`) is unchanged.
  - The control still must raise under both `replace` and `delete`.
  - The series moved because stream 1 now keys on F-15's block.

## What I tried that found nothing

- **e_bal against section 9 (`extended/ts_stats.py` `balanced`):**
  - Each trade contributes (x - e_bar_s,y) / (2 N_s,y) / |Y|. Summed by session this is u_d exactly.
  - SE_s² = D/(D-1) Σ u_d², over the sessions holding a trade. SE_w is the same sum over ISO (year, week) keys of
    the trading date (`ts_book.week_key`).
  - SE is the larger of the two, G is that one's cluster count, and t\* uses G - 1 df.
  - e_bal is undefined when any (side, year) cell of Y is empty. Y is passed explicitly in run 1 (CHOICE_YEARS), in
    run 2 (RANK_YEARS) and in the calibration (`years_of`).
  - `by_year=False` is mutation (vi). `unclustered=True` (each trade its own cluster, G = n) is mutation (i).
  - The hand test (`_hand`) implements the formula independently, and the module agrees with it.
  - `choose`, `rank`, `staged_settings` and `places` read e_bal only. `e_bar` survives only as beside columns.
- **The calibration (`extended/ts_calibration.py`):**
  - Section 14's streams 2 to 8 and cell order (`check_null_cells` parses the text).
  - mu0 on stream 6 at i = c R_0 + j. The pilots on streams 2 and 7 at i = s R_P + j.
  - W4 is read uncentred (mu0 = 0, no cell).
  - Each mutation is in its declared world, with its check: (iv) "any" is the whole pass line; (v) and (vi) are read
    by the mean check.
  - `verdict` passes only on declared W1 and W2 (both checks), declared W4 (mean), and every mutation failing.
  - The band is read at the replicates kept.
  - r0_twice is `net_r - 2 r0`, the anti-conservative direction (r0 < 0).
  - The centring leaves `mean_stat` uncentred.
- **W4 against section 17:**
  - 500 weekdays from 2020-01-06, which fall only in 2020 and 2021 (refused otherwise).
  - Calm sigma; ±0.2 ticks a minute through four sub-steps; sign by the session's year.
  - Long with probability 0.7 / 0.3, one draw a session, independent of the path.
  - W1's eight alerts and the five-account book.
- **Scratch check (exploratory, no result file, no F-15 key):**
  - Setup: 20 W4 replicates drawn at `default_rng([555000111, 3, j])`, fee 1.2, at about 1.4 s each. The key is
    outside the block and outside the red team's earlier scratch keys.
  - Declared e_bal: from -0.092 to -0.016, all below zero.
  - Pooled e_bar (v): from +0.020 to +0.085, all positive.
  - Half-balanced (vi): from +0.020 to +0.085, all positive.
  - At about 0.02 sd a replicate, R = 2,000 puts the mean check's edge near 0.001, so (v) and (vi) will fail it and
    the declared statistic will pass it.
  - These are scratch figures and are not a reading of record.
- **The gate:**
  - It runs after `check_count` (text only) and before `door.choose`. The test asserts an empty ledger after a
    refusal.
  - The subprocess test refuses each planted case: a failed record, no record, F-14's name, another prereg, another
    seed, and an edited CSV. It accepts a passed one.
  - `write_result` never overwrites, so a failed record cannot be replaced in place.
- **Seeds:**
  - No literal of the block in any tracked file but the declaration (`git grep` over wt/wt-features and master).
  - `TSS.key`/`rng` read the block from the pinned text.
  - Tests draw stream 1 only, on disjoint bases. Production streams appear only as keys, never as draws.
  - The script records `seed=TSS.seed_block()`.
- **Held-out:**
  - `ts_reader.check_session` is unchanged; only its messages changed.
  - The calibration's dates are 2020-2021 only.
  - `year_drift` and `trade_extras` read only the bars the door has already granted for the session.
  - Run 2's days are confined to 2022-01-03 to 2023-12-29.
- **Look-ahead:**
  - The sources are unchanged apart from docstrings and an import.
  - The new per-trade readings (`trade_extras`, `year_drift`, `trail_ny` terciles) are beside only and feed no rule.
  - The clock was checked: `exit_slot` is the exit bar's end index, so `o[j]` is its open; `fill_slot` is the fill
    bar's stamp, so `fill_slot + 1` is its index; `held` runs from the fill bar's open to the exit bar's end; `mu_y`
    runs from the 08:30 bar's open to the close of the bar ending 15:10, 400 minutes.
- **The freeze guards:**
  - `rows_of` recomputes K1 from the per-side counts and refuses a disagreeing `passes`.
  - `check_list` recomputes the list, the gap flags and the places.
  - Planted cases in `tests/test_ts_runner.py`: swapped in, order, a fifth, `p14` ranked in, listed on the pooled
    e_bar, a flag dropped, a place changed.
- **Tests run (light, OMP_NUM_THREADS=1, in the worktree):** `tests/test_ts_stats.py` and `tests/test_ts15_build.py`
  both passed (18 tests).

## What I could not check

- **The calibration's rates at R = 2,000:** whether e_bal passes W1's and W2's rate bands, and whether (i) to (iv)
  fail. This is the lead's clean run. A pilot of the W2 rates (a few hundred replicates) would be a small calibration
  in itself, so I did not run it.
- **Outside this build:**
  - The identity at 4 paths: the builder's report.
  - The full suite.
  - Q-294b's items: the production door, the news loader, production k\*(1) and the reporting items of m-4.
- **The W3 point is a property of the declaration, not of the build.** In W3, a side whose trades fall in only one
  or two of the ten weeks makes the declared statistic itself anti-conservative (section 9's n-5 note). Mutation
  (iii)'s failure there may therefore not separate t from z cleanly. W3's declared rates are beside by the file, so
  the build follows the file.

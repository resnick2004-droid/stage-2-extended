# Diff read: Q-297b fix round 2 and item 16 (`git diff 5a5faf6..3bb2d45`, wt/wt-levels)

**Target:** wt/wt-levels at 3bb2d45 (11 files), read against my notes `docs/reviews/Q297B_BUILD_REDTEAM_2026-12-13.md`
and `docs/reviews/Q297B_FIXCHECK_2026-12-14.md` (main tree, uncommitted) and the draft
`prereg/DRAFT_F-XX_combined_survey.md` at 3bb2d45 (section 1's B-I1 to B-I3 paragraph, lines 293-305; section 12's
inherited seeds, line 1251). F-13's original B-I text (`prereg/DRAFT_F-13_topstep_survey.md:599-610`) read for the
B-I2 interpretation.
**Scope:** one diff read under E-326 (a fix check, minor unless a material class appears). I block only on the five
material classes. The brief asked questions and offered no answer; nothing to set aside.

## Verdict: PASS with minors

- f-1, f-2, f-5 and f-6 are answered. f-1's fix does what the lead's symmetry ruling asks on every day-wide void and
  on every overnight-reading slot; one residual (the NY PM slot on H2-void days) is stated below as g-1, minor.
- The B-I1 to B-I3 runner matches the draft's stride, offset, seeds, keys and tolerance; every comparison can fail
  and each failure is planted; no key class can loosen a comparison.
- The new door in `survey_reading.baseline_arm` cannot be reached by any survey reading.
- Four new findings, all minor (g-1 to g-4). None is in a material class.

---

## 1. f-1: the registered baselines on the designs' data-void days

**What changed:**
- `combined_news.baseline_voids` (`extended/combined_news.py:192-210`): {day: reasons} from `day_calendar.day_flags`
  at `VOID_READS = (True, False)` under `triggers.JOURNEY`; a `TRIGGER_ONLY` reason (`no_0829_bar`,
  `prior_day_void`) refuses.
- `NewsRule.void_cut` and `void_removals` remove every row on a void day, by the same positional mechanism as
  `registered_cut`.
- `h4_rebaseline.registered_parts` (`scripts/h4_rebaseline.py:443-511`): after the rule's removals, house rows and
  additions on void days are cut; blocks rebuilt when any were; counts by reason in the meta; `voids` required exactly
  when a rule is given (`:444`), so the house path cannot take a void and a rule bundle cannot skip one.
- `build_registered_bundle` computes the voids from `rule_void_sources` (H2's flags, the bars' manifest, the
  early-close calendar: metadata, no bar) on the search-cut `days` (`:628-630`).
- `check_rule_bundle` is now "house rows less the rule's removals less the void removals, plus the admitted additions,
  none on a void day".
- The draft (line 303) adds one sentence in section 1.

**Checked, holds:**
1. **The void reading is a `p14` overnight reader's, and the `rl3`-only reasons cannot enter.** In `day_flags`
   (`extended/day_calendar.py:234-266`) the void list holds `_day_void`'s day-wide reasons and, with
   `reads_overnight`, `h2_void:*` and `h2_missing`; `no_0829_bar` enters only with `reads_0829` (False here), and
   `prior_day_void` goes to `prior`, never `void`. So the `TRIGGER_ONLY` refusal can never fire spuriously, and rl3's
   reasons can never reach a baseline. `P14Breakout().calendar_reads()` (registered span from 17:00) is
   `(True, False)` = `VOID_READS`, and the test `test_the_baselines_voids_are_the_designs_p14_voids` holds
   `baseline_voids` to `triggers.context_for(P14Breakout(), ...).void` day by day on a planted calendar (a data defect,
   an H2 void, and a prior-day void that must not appear).
2. **Same walk end as the naive coin.** The coin's context uses `walker.STAGE2`, the voids `triggers.JOURNEY`; both are
   `Rules(..., FLAT_ENTRY, ...)` (`walker.py:192`, `triggers.py:143`), so `_walk_last_stamp` and every day-wide void
   agree. `check_coin` now also refuses any coin row on a void day.
3. **Held-out:** `day_flags._check` refuses a held-out or confirmation day; the `days` passed are the search cut's.
4. **The void sources are bound:** `results/h2_overnight_flags.csv` and `config/calendar_early_closes.csv` are on the
   draft's deciding-files line; the bars' manifest is under the vendor manifest.
5. **No look-ahead in a decision:** these are research-only data-defect exclusions (`RESEARCH_ONLY`), applied to every
   arm by the same calendar; no trade's side, size or exit reads them.
6. **Planted tests** catch a void house row kept, a void addition kept, a non-void row removed, a bundle checked
   without the voids, and the house path given voids.

**Is the recomputation independent?** Partly. `scripts/combined_baseline_identity.void_days` calls the same
`rule.baseline_voids` on the same `rule_void_sources` as the build. It catches a build that skipped or mis-passed the
voids (the row check plus the `void_days` count), but not a wrong void reading inside `baseline_voids`. The independent
tie is the unit test above (`day_flags` against `triggers.context_for`), on a synthetic calendar only. See g-2.

**Exactly the designs' common voids?** Not exactly; see g-1.

## 2. f-2, f-5, f-6

- **f-2: answered.** `combined_additions.check_events` (`:141-163`) runs `a1_events` with `prior_ranges` over the
  build's `n` and `b` days and requires equality with A1's cached events of P-14's pattern, the four columns, every row;
  it refuses otherwise. It is called inside `registered` before the additions are built (`:277-279`), and its counts go
  into the identity. Plants (moved, side-flipped, dropped, extra) each refuse; another pattern's change is ignored
  (`tests/combined_rebaseline_child.py` `p14events`). Note: P-14's pattern is `brk` (k = 30), which `atlas_core.a_events`
  computes without `prior` (`vendor/stage2/propedge/outcomes/atlas_core.py:75-104`; only `pdhl` reads it). So the
  check validates the event code and the day lists; `prior_ranges` cannot affect P-14's FOMC-day events at all, which
  also retires my f-2 worry about the first day's missing prior.
- **f-5: answered.** `check_rule_bundle` (`combined_news.py:445-451`) now checks the kept house rows appear in the
  ruled table as an in-order subsequence (a greedy scan, which is exact for a subsequence test even with duplicate
  rows). A planted swap is caught (`test_the_kept_house_rows_keep_the_houses_order`).
- **f-6: answered.** The excuse is now `missing - Counter(dropped)` with `dropped` the build's
  `rule_sigma_dropped_rows`, each a full row key; the old (date, minute) form refuses. The build records them as
  `Counter(row_keys(t_use)) - Counter(row_keys(kept_trades))` (`h4_rebaseline.py:470`); `kept_trades` is
  `trades.iloc[...]` of `t_use` (`:284`, `:293`), same columns, so the difference is exactly the sigma-dropped rows (a
  test holds its length to `dropped_sigma_lt_2 + dropped_sigma_zero`). The excuse still trusts the build's own record
  of what sigma dropped, as my remedy asked; not a finding.

## 3. The B-I runner (`identity/combined_baseline_runner_identity.py`)

**Against the draft's text (line 293-305):**
- **Stride and offset:** `STRIDE, OFFSET = 10, 0`; `protocol()` passes them to `SS.Protocol`; the test holds the
  draft's phrase "every 10th search-year start (offset 0)".
- **Seeds:** `tuple(range(H4_J))`, every H4 seed index; `check_start_set` refuses unless H4's deciding rows hold every
  search session x every seed index exactly once, at the calendar's dates, and the runner's starts are their
  every-10th subset index for index and date for date.
- **Coin role:** `h4b_coin` issues `h4b_coins` via `three_way_seeds.issue` and `check_use(seed, "coin", H4-B)`; section
  12 lists `h4b_coins` "for B-I3 alone". No seed literal in the file (tested against `H4_ROLES`). Its use reproduces
  H4-B's draws in H4-B's own role and writes nothing: no collision.
- **Keys and classes:** `key_classes` requires the set to be `wave42_r2.REQUIRED` exactly, `net_month_12` among them,
  every key classed dollar or exact, the two sets disjoint; an unclassed key refuses. **Classing cannot loosen:** a
  count put in `DOLLAR_KEYS` would still be compared to 1e-6, which is exact for integers; a dollar key put in
  `EXACT_KEYS` is only stricter. `taken_mean` and `share_months_positive` compared exactly can only fail
  spuriously, never pass falsely.
- **Tolerance:** `|a - b| <= 1e-6` for dollar keys; blanks must match blanks; a blank against a number fails.
- **Refusals before any comparison:** constants' raw sha256; held-out dates in the protocol block, the calendar, the
  job's dates and the units file's start dates; the units file's bytes against its sidecar and against W42-R2's
  `units_files_sha256` (I confirmed that manifest records exactly the keys `naive_coin, p14, p15, p16`); the schedule
  sub-hash against H4-B's merged units manifest `schedules_sha256` (and `kept_schedule_sha256` when recorded; both
  exist in `h4_rebaseline.py:2852-2853`).

**Can the tests fail?** Yes. The B-I3 toy computes H4-B's way through a different code path
(`three_way_baseline.simulate` and `h4_audit.extract_unit_measures`, as `_h4b_start_chunk` does) and compares it
with the survey's `baseline_arm` at `VENDORED_D318`. Plants: one count off on an exact key, 2e-6 on a dollar key, a
blank for a number (each must fail at its own cell and only there); 4e-7 must hold; a missing start, a moved date, a
missing or repeated seed index, a held-out date and another offset each refuse. The verdict needs every identity
(`verdict`: a missing line is FAILS, a refused line REFUSED). B-I1 and B-I2 have plants.

**The worker's interpretations:**
- **B-I2 read as H4's I-5 check: acceptable, with a wording point (g-3).** F-13's text is "the naive coin's offers equal
  H4's I-5 source (its unchained offer list by `rc_dev_test.trades_hash`)". `b_i2` reads `_check_i5_coin_vs_p16`,
  which holds the I-5 source (in P-16's mode) to P-16's registered trades; that alone says nothing about the survey's
  naive-coin offers. The other half is carried by B-I3's precondition for `naive_coin`: the survey world's coin bundle
  (built by H4's own `build_naive_coin_bundle`) must have H4-B's `schedules_sha256`. Together they cover F-13's
  sentence; `verdict` requires both. No identity can drift unseen.
- **B-I3's minimal world:** `identity_world` sets `hist`, `cal`, bands and fees to None or NaN. `baseline_arm` at the
  identity threshold with no `news_out` reads only the job, the coin and the tick value; a read of any NaN or None
  field would raise or produce mismatches, so it can only fail, never pass falsely.
- **The extra refusals** (the schedule hash, the W42-R2 record): stricter than the draft, and they bind B-I3 to the very
  files and schedule H4-C and W42-R2 used. Acceptable.
- **"The registered rows are reported beside" as a count:** each line carries `registered` (B-I1, B-I2: the
  constants' `search_trades`) or `registered_rows` (B-I3: the units compared). A count, no value. Acceptable.
- **Key classing:** see above.

## 4. The door in `extended/survey_reading.py` (`min_rpc`, `identity_arm`)

**Not reachable by the survey's reading.**
- Every survey caller of `baseline_arm` passes no `min_rpc` (`combined_engine.py:357`, `combined_news.py:744`,
  `survey_reading.py:929`). With `min_rpc` None, `identity_arm` returns False (the causal threshold, as before), and
  refuses if the world's role is `h4b_coins`.
- `VENDORED_D318` is admitted only under `h4b_coins` on a real world or the tests' role on a synthetic world, only on a
  name in `BASELINE_LATENCY` (P-14e rejected, tested), and only with none of `dll_election`, `news_rule`, `m3`,
  `state_sizing` in the job args. I checked those are the real key names (`combined_news.py:86`,
  `combined_baselines.py:84`).
- The combined engine's world cannot carry `h4b_coins`: `combined_seeds.world_coin` admits only `combined_coins` and
  `combined_identity` on a real world (`combined_seeds.py:180-186`), and the engine refuses any other coin source.
- `identity_arm` runs before `world.coin()`, so a refused pairing draws nothing.
- The door's tests: each wrong pairing refuses; both admitted pairings admit; the default is causal.

No seed-role or threshold path into a decision.

---

## Findings (all minor)

### g-1 (minor). The baselines' void days are an overnight reader's for the whole day; a design's NY PM slot does not read overnight

**Where:** `extended/combined_news.py:192-210` (`baseline_voids` at `VOID_READS = (True, False)`, applied to every row
of the day); `extended/triggers.py:415-418` (`P14Breakout.calendar_reads`: overnight only when
`first <= RTH_OPEN + k`); `extended/survey_route.py:804-807` (each slot's context from its own windowed trigger's
reads); `extended/combined_base.py:44` (the base spans evening, asia, london, ny_am, ny_pm); draft line 303
("the designs' common data-void days ... H2's overnight voids").

**The residual:** on an H2-void day (`h2_void:*`, `h2_missing`), a design stands aside in its overnight-reading slots
(evening through NY AM) but still trades its NY PM `p14` slot (alerts after about 11:00 CT, reading no overnight bar),
and any day-mark slot. Every registered baseline loses all its rows that day, NY PM included. The day-wide voids (data
defect, early end, early close, no bar at the walk's last stamp) are common to every slot and are exact.

**The failure it allows:** under zero edge, supply is the channel. Near a tie, a few NY PM rows more for the design
than for the baseline on H2-void days could move the paired difference either way. The sign is unknown, and the scale
is bounded by the H2-void days, which my earlier light count found fewer than the FOMC days. That is the same kind of
asymmetry as f-1, much smaller.

**Why minor:** the rule is now declared in the draft, it matches the naive coin's own reading (a whole-day overnight
reader), it is symmetric on every day-wide void, and `void_removed_by_reason` already counts the H2 part.

**Remedy (wording and a printed count, before the pin):** reword the draft's sentence from "the designs' common
data-void days" to "the data-void days of an overnight reader over the whole day (P-14's registered span, as the naive
coin reads them)". Print the `h2_void` and `h2_missing` counts per baseline beside the pre-gate reading. If the lead
wants exact symmetry instead, void per row by the row's own alert time (an early-alert row reads overnight; an NY PM
row does not). That changes a declared rule and would need its own read.

### g-2 (minor). The script's "recomputed apart" void set is the build's own function

**Where:** `scripts/combined_baseline_identity.py:48-53` (`void_days`), docstring lines 16-20.

**The gap:** it calls `rule.baseline_voids(H4R.rule_void_sources(...))`, the build's own function on the build's own
sources. It catches a hook not wired or voids not passed, but not a wrong void reading. The synthetic unit test ties
`baseline_voids` to `triggers.context_for`; on the real calendar nothing does.

**Remedy (light, metadata only):** in the script, derive the set independently as
`{d : triggers.context_for(P14Breakout(), cal, d, 0).void}` on the same `days` (no bar read), and require equality with
the build's set, not only its count. Or reword the docstring to "recomputed", not "apart from the build's own".

### g-3 (minor; wording). B-I2's report names I-5 only; the half that checks the survey's naive-coin offers is B-I3's precondition

**Where:** `identity/combined_baseline_runner_identity.py:17-19, 314-321, 476-480`.

**Remedy:** say in the module docstring (and in B-I2's line, for example `"also": "B-I3 schedule precondition"`) that
F-13's "the naive coin's offers equal H4's I-5 source" is I-5 (the source against P-16) plus the naive coin's
schedule sub-hash against H4-B's `schedules_sha256`. Then the lead reading the JSON sees that B-I2's sentence is
covered by two lines.

### g-4 (minor; cosmetic). `void_removed_by_reason` truncates `no_bar_at_HH:MM` at the colon

**Where:** `scripts/h4_rebaseline.py:503-506` (`why.split(":")[0]`), with `day_calendar._day_void` writing
`f"no_bar_at_{label(last_stamp)}"` (`day_calendar.py:230`, `label` gives `HH:MM`).

**Effect:** the key reads `no_bar_at_15` (for example). This is a count label only. **Remedy:** split on the first
colon only for `h2_void:`, or key on the full reason.

## Not findings (noted)

- **The lead's earlier clean identity run (`q297-baseline-identity-b1`) predates the voids.** The rule bundles now
  differ on the void days, so `scripts/combined_baseline_identity.py` needs a clean re-run at the merged head before the
  pre-gate. That is a process step, not a defect.
- **The calendar key's file hash (`calendar_files`) does not include the void sources.** They are bound by the
  deciding-files line and the vendor manifest instead, so a change to them cannot pass the pin unseen.

## What I tried that found nothing

- `day_flags`, `_day_void`, `_prior_scheduled`, `label`: checked that `TRIGGER_ONLY` reasons cannot appear in `void` at
  the baselines' reads.
- The walk-end equality of `STAGE2` and `JOURNEY`.
- The kept-trades construction behind `rule_sigma_dropped_rows`.
- `atlas_core.a_events`: whether `brk` reads `prior`.
- `_check_i5_coin_vs_p16`'s report shape against `b_i2`.
- H4-B's merged units manifest fields against `schedule_problems`.
- W42-R2's recorded `units_files_sha256` keys. This read the manifest's parameter keys only, no value of any outcome.
- Every caller of `baseline_arm` and `world_coin`'s admitted roles.
- The job-arg key names behind `IDENTITY_OFF_KEYS`.
- An 8-digit literal scan of the added lines: none.
- The diff touches nothing under `vendor/`.
- **Tests:** `tests/test_combined_runner_identity.py` and `tests/test_combined_rebaseline.py` in the worktree at 3bb2d45 (OMP_NUM_THREADS=1, synthetic only, their child processes included): 49 passed, exit 0.

## What I could not check

- B-I3 on the real units files. They are H4-B's run outputs, not supplied in this tree, and the run is heavy. The
  preflight test confirms it refuses without them.
- The real-calendar count of NY PM rows affected by g-1. It needs the trade tables through `search_cut`; I did not
  read them.
- The whole suite (not run).

# Audit: `results/ts15_screen_calibration.csv` (F-15 stage 0, Q-296) -- 2026-12-11

The auditor, independent of the producing code. Every figure below is computed by
`<scratchpad>/recompute.py` (my own script, standard library only, no import of `extended/` or `vendor/`) from the
CSV's columns `section, world, statistic, level, value, band_hi, band_lo, lower_tail, passes, R` and the manifest; the
two Student-t tail figures come from my own numerical integration (`<scratchpad>/tz.py`). The producing code
(`extended/ts_calibration.py` at 6dde0df) was read only to learn what a column means.

## The file, its manifest, the declaration, the identity

- **File:** `results/ts15_screen_calibration.csv`, 85 rows (manifest `rows` 85), uncommitted in the main tree.
  sha256 recomputed `ad62c28f...12124b4` = manifest `sha256`. The copy in the clean checkout
  (`%LOCALAPPDATA%\stage2-extended-runs\q296-calibration\results\`) has the same CSV hash and the same manifest hash
  (`7f3c93e5...`): the collected files are the run's bytes.
- **Manifest:** `script` `scripts/ts_screen.py`; `git_commit` `6dde0df2807487f630629de9835a63e53931e7ff`,
  `git_dirty` false, the commit on `master` (and `wt/wt-features`); `seed` equal to section 14's block (the literal kept to the declaration, F-15's seed guard); `prereg_id` F-15; `exploratory`
  false; `timestamp` 2026-12-11T11:01:32+00:00; parameters R 2000, R0 2000, RP 200, `declaration_sha256` = the pin,
  `fee` 0.378 (float form 0.37799999999999995), `workers` 2, the pilots' traces, `excluded` counts, `w4` drift 0.2 and
  long 0.7, `passed` true. `provenance.clean_run`: checkout `q296-calibration`, marker `S2X_CLEAN_RUN`.
- **Clean run:** the checkout exists at HEAD 6dde0df; its `git status` shows only the two result files. The log
  `%LOCALAPPDATA%\stage2-extended-runs\q296-calibration.log` (87 lines) runs from the pilots to "calibration done in
  6235 s; passed True" and `EXIT 0`; the pilots' spreads are logged before any replicate (section 17's s_W rule, m-7).
- **Declaration:** `prereg/F-15_trigger_screen_w1.md`, pinned by E-400 at LF sha256
  `984396bb6e69d9c30bc5c9b37467a78a1c2c9ec7a07e66fa07c9c2631d6a18d2`. The working tree's LF text and 6dde0df's both
  hash to it; `python -m pytest -q tests/test_declarations_fixed.py` passes (9 tests).
- **Identity it rests on:** the walker's and the trigger library's identities on record, and the build's stage-2
  identity at 4 paths (P-14, P-16; run.lock job `q296b-identity4`) reported in E-403 (1). That last one is the
  builder's report: I found no `q296b-identity4` log under `%LOCALAPPDATA%\stage2-extended-runs\`, and the build red
  team lists it as outside its read. The calibration is synthetic (no bar), so it rests on the walker's booking rules,
  not on any Stage 2 path.

## The verdict re-derived

The pass rule as written (section 17, from line 1329; section 11's stage 0; section 17a item 7): the declared
statistic (e_bal, max(SE_s, SE_w), Student's t) passes in **W1 and W2** the rate check at 0.05 and 0.01 (rate at most
p + 2.576 sqrt(p (1 - p) / R)) and the one-sided mean check (mean uncentred e_bal at most 2.576 sd / sqrt(R)), and in
**W4** the mean check alone; and **each of the six mutations fails** in its declared world and check.

| headline | as reported (CSV `passes`, manifest) | my re-derivation | agrees? |
|---|---|---|---|
| W1 declared, rate 0.05 | 90 / 2000 = 0.045, True | band edges 0.03745 / 0.06255 recomputed; 0.045 <= 0.06255: pass | yes |
| W1 declared, rate 0.01 | 11 / 2000 = 0.0055, True | edges 0.00427 / 0.01573; pass | yes |
| W1 declared, mean | -0.04220 vs band_hi 0.00173, True | below the edge: pass (conservative, as section 9 predicts) | yes |
| W2 declared, rate 0.05 | 104 / 2000 = 0.052, True | <= 0.06255: pass | yes |
| W2 declared, rate 0.01 | 21 / 2000 = 0.0105, True | <= 0.01573: pass | yes |
| W2 declared, mean | -0.03771 vs 0.00444, True | pass | yes |
| W4 declared, mean | -0.04822 vs 0.00126, True | pass | yes |
| (i) unclustered, W1 rate | 0.132 and 0.0555, False | above both edges: fails, as required | yes |
| (ii) week_shift, W2 rate | 0.0835 and 0.0225, False | above both edges: fails, as required | yes |
| (iii) normal_z, W3 rate | 217 / 1998 = 0.1086 and 114 / 1998 = 0.0571, False | edges at R = 1998: 0.06256 and 0.01573; fails, as required | yes |
| (iv) r0_twice, W1 rate and mean | 0.8875, 0.694; mean +0.04560 vs 0.00173; False | fails both checks, as required | yes |
| (v) pooled, W4 mean | +0.05783 vs 0.00131, False | fails, as required | yes |
| (vi) half_balanced, W4 mean | +0.05789 vs 0.00132, False | fails, as required | yes |
| `passed` | true (manifest `parameters`) | all twelve conditions hold: **true** | yes |

Every rate row's band_hi and band_lo equals my p +/- 2.576 sqrt(p (1 - p) / R) at the row's R to below 1e-12; every
rate, lower-tail and 0.025 / 4 rate is an integer count over R; each row's `passes` equals my value <= band_hi (0
disagreements over the 85 rows).

**Each `passes` False row, by the declaration:**

| row(s) | the declaration's role |
|---|---|
| W1 `unclustered` rate 0.05, 0.01 | **required to fail** (mutation (i), the rate check) |
| W1 `r0_twice` rate 0.05, 0.01 and mean | **required to fail** (mutation (iv), "the rate check and the one-sided mean check") |
| W2 `week_shift` rate 0.05, 0.01 | **required to fail** (mutation (ii)) |
| W3 `normal_z` rate 0.05, 0.01 | **required to fail** (mutation (iii)) |
| W4 `pooled` mean; W4 `half_balanced` mean | **required to fail** (mutations (v), (vi), the mean check) |
| W3 `declared` rate 0.05, 0.01 | **beside, not deciding**: "the declared statistic's rates in W3 ... are reported beside" (line 1337); "If the declared statistic fails its pass line in W1, W2 or W4, the screen does not run" (line 1384) -- W3 is not in that list; W3 is "a mutation-detection world" (line 1302) |
| W4 `pooled` and `half_balanced` rate 0.05, 0.01 | **beside, not deciding**: W4 is "read uncentred only ... its rates are reported beside" (line 1315); mutations (v) and (vi) are read by the mean check only (lines 1352, 1357) |

Rows that read `passes` True but decide nothing (the `mean` rows of mutations (i) to (iii), every `rate_list`,
`excluded`, `pooled_mean`, `g_first`, `g_later`, `mu0`, `spread` row, and W4 declared's rate rows) are beside; the
code writes `passes` True on the beside rows by convention, so that column carries no meaning there.

**Consistency oracles (no simulation):**

- Mutation (iv) lifts every excess by r0's charge: mean(r0_twice) - mean(declared) in W1 = 0.0878000 and the same for
  the pooled means; (fee + 1 entry tick x $0.50) / (20 ticks x $0.50) with the manifest's fee = 0.0878000. Exact.
- Mutation (v)'s mean equals the declared row's `pooled_mean` beside in W4 (0.0578253 both): the same statistic.
- Mutations (i), (ii), (iii) leave e_bal unchanged: their `mean` rows equal the declared ones exactly.
- Mutation (iii) only swaps a quantile for a smaller one, so its rejections are a superset of the declared ones: its
  rate exceeds the declared rate at every level (by 35, 45 and 37 replicates of 1998 at 0.05, 0.01 and 0.025 / 4).
- Section 17's analytic predictions hold: (i) predicted 0.1337 / 0.0584, observed 0.132 / 0.0555; (ii) predicted
  0.0795 / 0.0232 (normal law), observed 0.0835 / 0.0225.
- W3's exclusions: a coin a week over 10 weeks of one year leaves one side empty with probability 2 x 2^-10, so about
  3.9 of 2000 expected; 2 observed (plausible). W1, W2 and W4 exclude 0, as expected.
- The declared mean e_bal against mu0: W1 +0.00059 (0.87 standard errors of the mean), W2 -0.00059 (-0.34), W3
  +0.00888 (1.45); no sign of a centring error.

**Seeds and sizes:** the manifest `seed` = section 14's table (its literal kept to the declaration, F-15's seed guard); R 2000 and R0 2000 (section 17, line 1272
and 1322) and RP 200 (line 1290) as declared; the replicate rows carry R 2000 (W3: 1998 kept, the declared exclusion
rule, the band read at the replicates kept). The pilots: W2's bisection stopped at step 1, s_W 1.0, share 0.4945
(within 0.5 +/- 0.05, as declared); W1's at step 1, spread 1.0, within-session share 0.2967.

## Findings, most serious first

1. **minor -- mutation (iii)'s failure in W3 is implied by the declared statistic's own failure there, so as a gate
   it shows little.** W3's declared statistic rejects at 182 / 1998 (0.0911) and 69 / 1998 (0.0345), above both band
   edges. Because normal_z's rejections contain the declared ones (same LB, a smaller quantile), any mutation of this
   form would have failed W3's absolute pass line, including a no-op. The swap's own effect is visible in the paired
   increments (35 and 45 extra replicates). Counterfactual: if the declared statistic were exactly nominal on t with
   9 degrees of freedom, the normal z would reject at about 0.0672 and 0.0225 (my numerical t tail). That is above the
   edges 0.0626 and 0.0157, but only about 0.8 and 2.0 Monte Carlo standard deviations above them. So (iii) would
   probably still fail, but thinly at 0.05. **What the declaration says about W3 for the declared statistic:** W3 is
   "a mutation-detection world" (line 1302); its declared rates are "reported beside" (line 1337); a declared failure
   stops the screen only in W1, W2 or W4 (line 1384). Section 9's n-5 note (lines 911-915) expects the SE and the
   degrees of freedom to be approximate when "one side's trades in a year fall in few clusters", that "the SE can
   understate slightly there", and that this touches only the ranking score and LB beside. **So the pinned rule is
   followed, and `passed` is not affected.** The red team's reading (`docs/reviews/Q296_BUILD_REDTEAM_2026-12-11.md`
   lines 225-228) is correct.
2. **minor -- the observed W3 over-rejection is larger than n-5's "slightly".** 0.0911 at 0.05 and 0.0345 at 0.01
   are about 1.8 and 3.5 times nominal. The mechanism n-5 names fits this size: a side held in one week contributes
   nothing to SE_w, and with 10 coin weeks a side holds two weeks or fewer with probability 2 x 56 / 1024, about 0.11.
   It decides nothing here. On real bars it matters only where a pick's side-year trades bunch into few weeks, and
   K1's 50-per-side-per-year line makes that unlikely; W2 (about 52 weeks a year) passes. It should be stated beside
   any LB of section 9 that is cited.
3. **minor -- mutation (iv)'s check read as "either fails".** The code's `MUTATION_CHECK["r0_twice"] = "any"` makes
   (iv) count as failing when either the rate or the mean check fails. The declaration reads (iv) on "the rate check
   and the one-sided mean check" (line 1350). Here both fail (0.8875 and 0.694 against the edges; mean +0.0456 against
   0.0017), so either reading gives the same verdict.
4. **minor -- choices the declaration left to the build, fixed in code before the run (not post-hoc, labelled in the
   code).** W1's pilot rule is a bisection over the drift spread to a target of 0.3 within 0.05. The declaration says
   only "about 0.3" and "the build sets" it; the docstring calls this "an interpretation". Both pilots bisect over
   (0, SIGMA_CALM = 4), which the declaration does not specify. Both are committed at 6dde0df and come before any
   replicate, and both pilots converged at step 1. I found **no unlabelled post-hoc choice**: W4's 0.2 drift and 0.7
   lean, the exclusion rule, the streams, R, R0 and RP are all as declared.
5. **minor (provenance) -- the CSV holds aggregates only.** The per-replicate values are not in the file. So the
   rates, the means and each mean row's sd (implied sd: W1 0.0300, W2 0.0770, W3 0.2728, W4 0.0219) cannot be
   re-derived from replicates. The verdict can be: it reads only value against band. The rate bands are fully
   recomputable; the mean bands are not. The manifest's `description` is empty and `notes` is null. The log names the
   host but not the command line or the commit; the manifest carries both.
6. **minor -- the stage-2 identity at 4 paths that E-403 reports was not verified here** (no run log found). For this
   synthetic result it is not load-bearing.

No blocking finding. No confirmation-window or held-out read. The CHARTER 4 zero-edge journey ceilings (P(pass) <= 2/5,
E[gross funded payouts] <= $2,000) do not apply: this file holds no journey reading.

## Held-out reads, for the ledger (checklist item 6)

**None.** The calibration draws synthetic worlds dated from 2020-01-06 (W1 and W4 500 weekdays; W2 104 weeks ending
2021-12-31; W3 10 weeks). It reads no bar. The calibration module imports no reader, and the vendored engine is
imported only for `atlas_a3.fee_by_stop`'s fee. `results/read_ledger.jsonl` is unchanged from HEAD, identical to the
clean checkout's copy, and has no line dated 2026-12-10 or 2026-12-11 and no `heldout_*` line at all. Nothing of the
2024-01-02 to 2026-07-16 years or of the window from 2026-07-17 is read. No row of this file reaches
`results/variants.jsonl`.

## The count

The calibration is not a design search: there are no variants (`variant_count` null) and no k (F-15 has none; E-400).
It reads 4 worlds, the declared statistic and 6 mutations, as section 17 states.

## Failure protocol

No check failed: the verdict, every band and every oracle agree. The two W3 declared rows with `passes` False are
beside by the declaration, not failed checks. They are recorded under findings 1 and 2, with the mechanism n-5
names as the diagnosis. Nothing was rerun.

## Assumptions carried

Stage 2's MNQ fee at a 20-tick stop (`atlas_a3.fee_by_stop`, the `assumed` profile; manifest `fee`); the walker's
stop booked at exactly S ticks (section 9 (e); nil at T = S); synthetic worlds whose bars open at the previous close
(so section 9 (d) 1's unread-flatten-bar residual cannot occur here).

## Verdict

**Clean with caveats.** `passed` = true is correct by the pinned rule as written: all 12 deciding conditions are
re-derived from the CSV and every band is recomputed. Caveats: (1) mutation (iii)'s W3 failure is implied by the
declared statistic's own beside failure there, so its teeth rest on the paired increment, not on the gate; (2) W3's
over-rejection, about 1.8 and 3.5 times nominal, is more than n-5's "slightly"; (3) (iv) is coded as "either check",
which is moot here; (4) the W1 pilot's tolerance and both pilots' bounds were build interpretations, fixed before the
run; (5) the CSV holds aggregates only.

**Not verified:** the per-replicate rates, means and sds (not in the file); the code's correctness beyond what the
oracles test; the 4-path stage-2 identity of E-403 (no log found); the fee's derivation inside `atlas_a3` (I checked
only that it is the value charged, through the exact (iv) shift).

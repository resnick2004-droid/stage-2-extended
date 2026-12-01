# Red team: H3-D's declaration draft, first read (2026-11-29)

**Target.** `prereg/DRAFT_H3_three_way_deciding.md`, wt/wt-h3a at 6f826b7. Its LF sha256 is `d45bd128...6ceab6`; I
recomputed it from the worktree and from `git show 6f826b7:`, and both match the brief. Its tests are
`tests/test_h3d_draft.py`.

**Read against.**
- `prereg/H3_three_way.md` at its E-279 pin, LF `98c5bb94...`.
- The design note `docs/plans/THREE_WAY_TEST_design.md`, both at the version H3 pins (LF `e7d63a6a...`, commit
  93e5248) and at HEAD (LF `e4bbe849...`).
- F-13's draft at wt/wt-fs1 cf0de24, LF `c3412ffb...`, which equals E-311's hash.
- The decision rows E-279, E-283, E-290, E-291, E-295, E-296, E-299, E-305, E-310, E-311, E-312 and E-313.
- The stop audit (N-1 to N-10) and the Q-233 note.
- The code: `extended/three_way_seeds.py`, `extended/h3a_report.py` (`H3_BUILD_FILES`),
  `extended/three_way_stats.headroom_needed`, `extended/wave42.py` and `extended/wave42_r2.py` (the output keys,
  `headroom`), `extended/family_stats.conjoint_mdl_grid`, and `docs/plans/scripts/three_way/three_way_arith.py`.

**What I did not do.** I changed nothing in any tree. I read no bar, no held-out outcome and no NQ from 2026-07-17. Of
the held-out calendar I read only its row count, `results/q82_judged_sessions.csv`: 657 sessions. That is a calendar
fact, and W42-R1 and W42-R2 already read the same file. The brief points to no answer. The draft makes no
recommendation on its nine questions ("this draft resolves none of them"), so there was none to discount.

## Verdict: **must be re-declared** (BLOCK)

Eight blocking findings and eleven minor ones.
- **The power gate.** As written, D3 can report power that the held-out test will not have. D3's own pass rule is not
  fixed, and its limit clause uses the headroom form that E-296 replaced.
- **The laxity stop.** As sized, D1's stop cannot fail for any plausible laxity, and the draft offers no control that
  shows it can.
- **Choices still open.** Several free choices are not yet made: which designs and arms D1 and D2 run, the baselines'
  schedules on S1, and the whole-pipeline power. Whoever builds the runner would make them, and the H4-B readings are
  on disk.
- **The seed items.** The seed items need an edit to a file that H3's pin freezes.
- **The order with F-13.** The pin order with F-13 cannot be met as the blanks are written.

## Blocking findings

### B-1 (blocking): D-part histories are not tied to the held-out test's start sets E_h, so D3's power can be overstated

**Where.** Draft l.99-104 (S1 fitted and S2, with no history length), l.130 (S1's fit sets every `S1Params` field
except `n_sessions`), l.351-356 (Appendix A: "each start the pinned calendar's complete starts at horizon 252 after
the purge") and l.88-91 (the 504-session purge).

**The evidence.**
- Under 2.2 (a), the deciding width is sqrt(ln(1/alpha) x sum c_u^2 / 2), with sum c_u^2 proportional to
  1 / (J |E_h|). Power therefore runs through |E_h| directly.
- The held-out test reads 657 sessions, so 406 starts are complete at h = 252.
- The search calendar holds 1034 rows (its manifest). After the 504-session purge, 530 starts remain.
- W42-R2's own power arithmetic already uses the held-out counts: `wave42.py` l.779-784, `power.test_starts` and
  `q_factor`, from `HELD_OUT_CALENDAR`.
- The note's plan priced every D row at the held-out weekday bound, T = 412 (`three_way_arith.py` l.419, l.428-431;
  H3 Appendix A).
- The draft swaps in the search calendar. It also leaves S1's and S2's history lengths unstated, so the start-year
  groups of (Y) and the starts of the long-run gate at H_g = 504 are undefined.

**The failure it allows.** At alpha = 0.05 / (13 x 14), c = sqrt(2 ln(1 / alpha)) is about 4.05. Take a pair whose
power is 0.80 at 530 starts and whose sigma_u is 1. At 406 starts its power is about 0.59, and at sigma_u = 0.3 it is
about 0.17 (my arithmetic, in the 2.5 normal form). D3 passes the gate, and the held-out test then has a fraction of
the power the gate printed. The k and the held-out years are spent on a test that was never powered.

**The remedy.**
- Declare every D history, on S1 and S2 alike, at the held-out test's structure. Its session count and its complete
  starts per dimension horizon are copied by key from W42-R2's `power.test_starts` (one more blank, B-1's kind).
- Give the year boundaries of the held-out calendar's start-year groups, so (Y) is simulated as it will be read.
- Drop the purge from D's starts, or state why it applies to a synthetic history.
- Give the S1 fit's `n_sessions` the same rule.

### B-2 (blocking): D3's deciding rule is not fixed, and its grid rule can pass on noise

**Where.** Draft l.134 (the grid), l.155-159 (28 rates, 5 MDLs), l.187-196 (section 10) and l.232-233.

**The evidence.**
- The text never says which of the five MDLs (P1, P3, P4 at three values of a) decide, or whether all must hold. It
  never says whether P2's three rates decide, or whether the gate must pass on S1 fitted, on S2, on both, or pooled.
- `family_stats.conjoint_mdl_grid` (l.523-538) returns the **first** grid point whose empirical pass rate reaches
  pi\*. It does not require the rate to stay above pi\* at the larger points. With 0.5 and 0.75 times delta\* on the
  grid, "MDL <= delta\*" therefore passes when any of three noisy rates reaches 0.8.
- D3's pass rates rest on R = 10 histories at an M not yet declared (l.133). At J = 1000 and the note's M = 2000 that
  is about 20 draws a rate. With 20 draws, a line whose true power at delta\* is 0.75 reaches 16 of 20 about 41 % of
  the time, before counting the two lower grid points.
- The full-J check (l.195-196) is "printed against 2.5's formula" and fails nothing. It is the only end-to-end check
  of the formula the MDLs rest on, so it is a check that cannot fail.
- "If 2.5's formulas need more seeds, the gate fails" (l.124) names no output that decides it.

**The failure it allows.**
- An underpowered line passes the gate by Monte Carlo luck, or on whichever line or history class happens to clear.
- That choice can be made after D3's rates are seen.

**The remedy.**
- Name the deciding set: every one of P1, P3 and P4 at each a, on S1 fitted and on S2 separately. State P2 as beside,
  or as deciding.
- Decide on the pass rate **at delta\* itself**, by a one-sided Clopper-Pearson lower bound at a declared level
  (Bonferroni over the deciding lines) at least pi\*. If a grid MDL is kept, make it monotone: the smallest grid point
  at and above which every point passes.
- Declare a floor on the draws a rate, so the cut in B-7 below can never thin it.
- Make the full-J check deciding at a declared tolerance against 2.5's formula.
- Name W42-R2's `power.J_needed_within_declared` as the key that fails the gate on J.

### B-3 (blocking): D1's laxity stop cannot fail at the J and M the draft implies, and no control shows it can

**Where.** Draft l.148-151, l.171-173 ("on J seeds"), l.206-211 and l.133.

**The evidence.**
- The pinned note's 2.6 item 2 counts rejections "on floor(M / J') disjoint groups of a declared J'". The draft
  declares no J', and section 9 runs the rule on J = `wave42.TEST_SEEDS` = 1000.
- At the proposed M = 2000, that gives about 2 antithetic tests and 1 disjoint test a history. Pooled over 10
  histories, n is 20 and 10.
- My arithmetic at the stop's one-sided confidence of 1 - 0.05/12:
  - at n = 20, the smallest flagged count is 5, 3 and 2 at the levels 0.05, 0.01 and 0.001. A true rate of about
    4.6, 13 and 83 times the level is flagged half the time;
  - at n = 10, the multiples are 7.1, 26 and 162.
  - At J' = 100 they would be about 2.5, 4.7 and 27 (n = 100) and 2.0, 3.8 and 13 (n = 200).
- The per-set centring premise (l.140) would also be computed on 2 sets.
- M is re-declared after the D-probe, so n can still fall.
- No planted-lax control exists. The draft never shows that its stop flags a defective rule.

**The failure it allows.** A rule lax by a factor of five at 0.05, or by fifty at 0.001, passes D1. The search then
goes on to its go row on a "no laxity" that the check could not have produced otherwise.

**The remedy.**
- Run D1 at a declared J', with H3-A's `J_PRIME` = 100 as the precedent, and give a floor on n for each pooled count.
- Print, before the pin, the note's 2.6 arithmetic for that n: the smallest flagged count, and the multiple detected
  half the time.
- Add a planted-lax control on D1's stored per-replicate lower limits (stored under N-2). Use a declared lax variant,
  for example the bound's square-root term halved, or a t interval. It must be flagged at the stop's rule, and a
  control that is not flagged fails D1's premises.
- Add a plant at 0 to D3's grid as the pipeline's size control.

### B-4 (blocking): D3's limit clause uses the headroom form that E-296 replaced

**Where.** Draft l.189-190, "every limit's headroom at least z_pi sigma_M / sqrt(J) (`three_way_stats.headroom_needed`)".

**The evidence.**
- `three_way_stats.headroom_needed` (l.524-527) is z_power x sigma / sqrt(J). That counts one noise, uses z_pi, and
  has no start scaling.
- E-296 (1) found that the single-noise headroom refuses a design equal to the best baseline far above the nominal
  rate. W42-R2's `headroom` (`wave42_r2.py` l.190-) counts the test's noise and M_best's search-seed noise, scaled by
  the start counts, at `headroom_z` = z_n over n_L limits.
- B-3 copies W42-R2's `headroom_z` (l.121), but section 10 never uses it.
- F-13 l.865-867 asks for E-015's condition **simulated**: an equal design passes every limit together, with at least
  pi\*, on the same run.

**The failure it allows.** W42-R2 set the limits with the larger two-noise headroom, so the smaller one-noise test
passes them by construction: the clause cannot fail. And where the two forms disagree, the gate reads the form ruled
defective.

**The remedy.**
- Replace the clause with W42-R2's `headroom` at B-3's `headroom_z` and `limits_set`.
- Add the simulated E-015 check on S1 fitted and on S2. This is the only reading that carries history-to-history
  variation in M_best. Decide it at pi\* jointly over the limits.

### B-5 (blocking): the designs and arms of D1 and D2, and the baselines' schedules on S1 fitted, are unnamed

**Where.** Draft l.148-154, l.99-101 and l.187-188.

**The evidence.**
- D1 is "the size checks on the pinned rule", but no design is named. H3-A named `A1_DESIGN` (Appendix C).
- D2's pair, "the finalist itself" or "stylised" (note 2.7), names no design on either class. No finalist exists.
- S1 is fitted to one design's trigger stream (the best baseline's rate, l.130), and it has two streams. Yet D3 runs
  "against all four baselines". How the three other baselines and the naive coin get schedules on S1 is not
  declared.
- Appendix A's 3 and 6 arms are not itemised.

**The failure it allows.** The builder chooses D1's design, D2's pair and the baselines' S1 mapping. These choices
move D1's size and D2's history-null rate, and they move D3's sigma. The H4-B readings and P-14's early-look figures
are already on disk (E-290 (7), E-291).

**The remedy.**
- Name D1's design. The best baseline (B-5's `planted`) and the planted finalist at delta\* are the natural pair.
- Name D2's pair and its label on each class.
- Give each baseline's S1 schedule rule. One option is a fitted stream for each baseline, which needs S1's
  generator extended with the extension declared. The other is to run the four-baseline comparison on S2 only and
  say so.
- List every arm of each part.

### B-6 (blocking): blank B-8 (the whole-pipeline power) cannot be filled mechanically

**Where.** Draft l.160-162, and section 20 question 8.

**The evidence.**
- F-13 l.859-865 makes the go row require pi\* on the **whole selection pipeline**: the screen, the promotion, the
  deciding size, the top 4, the keep rule, the plateau with the planted design's neighbours, and then the held-out
  line.
- B-8's fill source is "the citing search's pinned text and its built `survey_parts.py`". Neither fixes what H3-D
  must decide: how many synthetic designs equal to the best baseline enter, how they are generated, how the
  neighbours are planted, the replicate count, and which stages are simulated rather than modelled.
- No cost exists for any of it in Appendix A.

**The failure it allows.**
- The competitor count and the neighbours' law are made by whoever "fills" B-8, after the H4-B readings exist.
- These settings swing the selection power most, so the person filling B-8 can produce a pass or a fail.

**The remedy.**
- Declare the pipeline simulation's structure now, in H3-D's text: the competitor law and count (the survey's
  declared cell count), the neighbours' rule (F-13's "equal in expectation"), the stages, R, and the deciding rule
  (as in B-2). Only F-13's frozen stage counts are read by reference (B-8 below).
- If the D-probe prices it above the cap, the gate fails, or a reduced form declared now is used. It is never
  dropped.

### B-7 (blocking): the seed items edit a frozen file, and P3's pools have no coin role

**Where.** Draft l.250-261, l.282-285, l.136 and l.25.

**The evidence.**
- `extended/three_way_seeds.py` is in `H3_BUILD_FILES` (`h3a_report.py` l.90-98), and H3's head holds the tree's copy
  equal to 4c07026's. E-313 found the same block: any edit makes H3-A refuse with "build files moved".
- The draft's three seed-module items (`SMALLER_J_H3D`'s field rule, the D-probe's history indices in D1, D3's plant
  ids from 1) each need `FIELD_RULES` or `ROLE_USE` changed there. A3 and the stress run under H3-A's runner and need
  that file unedited.
- `ROLE_USE` gives `h3d3_plants` only the `plant` kind. P3's tilt pools ("a hundred times J under `h3d3_plants`")
  must read race uniforms. Coin kinds are refused there, and the journey reads coin keys, so the pool's coin role,
  part and history indices are undeclared.
- The draft does not say whether the bisection reuses one pool across iterations, which common random numbers need
  for a monotone search. It does not say whether epsilon is set per history or pooled.

**The failure it allows.**
- Either H3's pin breaks, or the field rules go unenforced. Then a D3 plant at id 0 reads `SMALLER_J_H3D`'s stream
  without a refusal: one stream in two roles.
- Or the builder puts P3's pool coins under `h3d_coins` in D3 at indices that collide with D3's own coin fields.

**The remedy.**
- Put H3-D's field rules in a new module, as E-313 did for the survey: `extended/h3d_seeds.py`, checked by H3-D's
  runner before any draw, with mutants killed. H3's nine files stay untouched.
- Declare P3's pool coins: role `h3d_coins`, part D3, history indices from D3's R + 5 on, the same pool for every
  bisection step, and epsilon per history (or pooled, stated).

### B-8 (blocking): the pin order with F-13 is circular as the blanks are written

**Where.** Draft l.128-129 (B-6 and B-7, "as pinned in its row") and l.267-268. F-13 l.821 and l.1035 cite H3-D's
LF sha256 before F-13's own pin.

**The evidence.** Each file's pin waits on the other's. Filling B-6 and B-7 after F-13's pin means editing H3-D after
H3-D's pin. Filling them from F-13's unpinned draft takes values from a text that can still change. n_min = 21, the
quantile 0.05 and the minimum of 21 are already written in F-13's draft as values (l.760, l.762), and none comes from
any output.

**The failure it allows.**
- H3-D's pinned hash no longer describes the text that runs.
- Or F-13 cites an H3-D hash, and the H3-D text later edited no longer matches it.

**The remedy.**
- H3 l.14 makes n_min and the gate's quantile and minimum "that text's", so H3-D declares them itself, as values with
  their outside sources (the note's 3.4, D-145). F-13 then cites H3-D for them.
- For B-8's stage counts, H3-D names F-13 by path and "its pinning row". It does not name F-13's hash. The runner
  refuses unless F-13's pin row exists and the file's LF sha256 equals that row's. H3-D runs after F-13's pin anyway
  (question 5).
- Then only F-13 carries the other file's hash, and the circle is gone.

## Minor findings

- **m-1 (minor): the draft cites line numbers from a version of the design note that H3 does not pin.** It claims the
  note "at the LF sha256 H3's head fixes" (l.53-54), but its line numbers are HEAD's (e4bbe849): l.684, l.709-713,
  l.736, l.779 and l.788. In the pinned version, l.684 is a heading. The pinned 4.1 says "J and m set by 2.5's
  formulas ... H3's declaration", and "J fixed by W42-R1" exists only in the later version (c72526d). Cite the
  pinned text. State J = `TEST_SEEDS` as H3-D's own choice, a departure from the pinned 4.1 justified by E-283.
- **m-2 (minor): section 19 reads "(Empty.)", but four choices were made after outcomes existed.**
  - the stress on A1's history 0, made after A1's per-history results and N-1 were seen;
  - E-295 (e) carried into D1 after N-1 showed it binding;
  - `D_SIZE_MULTIPLES`;
  - S1's estimators, made after the H4-B readings and the early look.

  List them, and say whether their author had seen those figures.
- **m-3 (minor): the S1 fit row contradicts itself.** It says "no H4 output is read" (l.130), yet it fits on B-5's
  `planted`, which is an H4 result through W42-R2. Reword it as "only through W42-R2's output".
- **m-4 (minor): the complete-start clause names no calendar** (l.191): held-out by `power.test_starts`, or the
  search years. As written it cannot fail on either (about 154 or 530 starts, against 21). Say it is a calendar fact.
- **m-5 (minor): the verdict's settings are incomplete.** "Placement off" and "Focused Trader Program off" are not
  stated for D's Topstep rules. Only the denial is.
- **m-6 (minor): the smaller-J report changes H3-A's declared model.** The deferred report was "normal at each pool's
  own sd" (H3 l.145). The draft evaluates it at Topstep's B-1 and B-5 on toy pools, and A1's per-seed data was never
  stored (N-2). State this as a departure. Declare one generator threaded in a fixed order over the six values (H3's
  rt 8).
- **m-7 (minor): the dependence statement describes code that is not built.** It reads "share one base arm by
  construction, as A1's did" (l.176). Make it a build rule of D1's runner, with a test.
- **m-8 (minor): the D-probe's draws are only half declared.** Its history indices are given for coins only. Declare
  its `h3d_histories` indices (from R on) and that it writes no outcome column.
- **m-9 (minor): S2's block joins are not declared.** The rule is missing for a trigger's state at a join (the prior
  session's levels, `trail20_range_pts`) and under the mirror.
- **m-10 (minor): one H3-D a firm (question 9).** State that the part ids D1 to D3 are Topstep's H3-D's alone, and that
  D3's power is that of the first finalist in the joint test's order.
- **m-11 (minor): two fill rules and one test are loose.** B-4 should read `null_journeys.floor.value`; the floor is a
  dict. B-5's `planted` is the string "<name> + delta\*", parsed to the name. The tests' `UNREAD` pattern accepts any
  sentence containing "never", which is a weak control.

## The nine questions of order (my view, on the merits)

1. **"Before H4 is read".** It cannot be met literally. H4-B has been read, and P-14's readings have been seen. Read
   it as "no H3-D choice reads an H4 number except W42-R2's one output, by key". Freeze every free choice, with its
   hash in a row, before Q-189's output exists.
2. **Pin before or after Q-189.** Before. B-1 to B-5 become run-time reads by key of the W42-R2 output whose sha256
   is in Q-189's row. That is not an edit, and it proves the choices preceded delta\*.
3. **k = 13 at the pin.** Keep it, re-declaring only if a row assigns 13 elsewhere before the run. The lookups for
   k = 14 to 20 cover the move after the run, and they need B-2's deciding rule to be meaningful.
4. **The F-13 circle.** Break it as in B-8: H3-D owns n_min and the gate's quantile and minimum, and names F-13 by its
   pin row, not its hash.
5. **When H3-D runs.** After F-13's pin and before its go row. Template v3 (E-284) and F-13 section 9 govern; the
   note's "before any search pin" is older.
6. **The build and the probe.** The build comes before the pin (B-9 filled, H3's precedent). The probe may follow,
   with sizes re-declared only by splitting, never by cutting D1 or D3 below their declared floors. F-13 cites R and
   those floors, not M.
7. **J's owner.** H3-D owns J and declares J = `TEST_SEEDS` (1000, pinned before H4 at E-283). m does not arise. The
   draft must cite the pinned note correctly (m-1).
8. **D3's scope.** The whole pipeline, as F-13 requires. It is declared structurally in H3-D (B-6), not left blank.
9. **One H3-D or one a firm.** One a firm, with fresh part ids or a fresh block for each other firm (m-10).

## What I tried that found nothing

- **The seed block.** It equals `three_way_seeds.ROLES` by role. Every listed kind and part is permitted by
  `ROLE_USE`, P3's pool coins (B-7) aside. There is no new seed and no block literal outside the table.
  `tests/test_h3d_draft.py` passed (21 tests), with no cache or bytecode written and `git status` empty before and
  after.
- **The held-out years.** No part reads a held-out session. The refusals cited exist in H3's build. There is no
  judged-block read.
- **The counts.** 12, 120, 8, 28, 5, 231, 6, 15 and 4 are each the product the draft writes (the test, and my check).
- **The traced numbers.**
  - `search_calendar.csv`'s sha256 `dfd75dad...` equals the file's and its manifest's.
  - The H3 citations hold: l.143, 145, 148, 151, 368-371, 408-411, 440-441 and 466-467.
  - The F-13 citations at cf0de24 hold: l.36-38, 760, 762, 766, 816-822, 827, 850-855, 859-865 and 1035.
  - `three_way_arith.py` l.428-431 matches the R values.
  - `test_three_way_keys.py` l.324-325 is the read of `SMALLER_J_REPORT`.
  - No typed result number.
- **The W42-R2 output keys.** `delta_star`, `form`, `dimensions`, `weights`, `budgets.primary`,
  `limits.values`/`limits_set`/`headroom_z`, `null_journeys.floor` and `power.pair_sigma`/`planted` all exist in
  `wave42.py` (l.668-831).
- **The level and the IUT.** alpha = 0.05 / (k (k + 1)) at k = 13, with every baseline beaten at the full level.
  The gate is at 25 % denial with 0 % beside, and the verdict at 0 % denial.
- **Look-ahead in S1's fit.** v(t) is read on bars closed before the session; the regime split and the AR fit are
  fits of a generator, not features at an alert.
- **The dependence (E-312 (2)).** The Bonferroni stop is valid under any dependence. The text forbids adding or
  multiplying across the two classes.

## What I could not check

- Whether the D-parts' arithmetic at the held-out structure fits the 8-hour cap. That needs the D-probe, which needs
  the runner, and none of it is built.
- The W42-R2 output values: Q-189 has not run.
- Whether the drafter saw the H4-B readings or the early-look page: there is no record.
- The exact draws per rate behind B-2's figures. M is not declared, so the 20 draws assume the note's M = 2000.

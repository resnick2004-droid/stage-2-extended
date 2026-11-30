# Red team: H3-D's declaration draft, second read (cycle 2 of 2, 2026-11-29)

**Target.** `prereg/DRAFT_H3_three_way_deciding.md`, wt/wt-h3a at 6e763ab (the revision is f50b351). Its LF sha256
is `b1bacaafadcb37c188f5b5441b469ec351c4b84a4153438e59d53420ec0f417e`. I recomputed it from the working file and
from `git show HEAD:`, and both equal the brief's value. The worktree's `git status` was empty before and after my
checks.

**Read against.**
- My first read, `docs/reviews/H3D_DRAFT_REDTEAM_2026-11-29.md` (master).
- E-312 (2) and E-314 (`DECISIONS.md`, master).
- `prereg/H3_three_way.md`. Its LF sha256 recomputed equals E-279's `98c5bb94...`.
- The pinned design note. I took it from `git show 93e5248:`, and its LF sha256 recomputed equals `e7d63a6a...`.
- F-13's draft at wt/wt-fs1 cf0de24, l.848-870.
- F-13's seed module on wt/wt-fs2 94f4d40 (`extended/survey_seeds.py`, read with `git show`).
- The code: `extended/h3d_seeds.py`, `docs/plans/scripts/three_way/h3d_plan.py`, `tests/test_h3d_draft.py`,
  `extended/three_way_seeds.py`, `extended/three_way_keys.py` (`KEY_KINDS`, `seed_key`),
  `extended/three_way_stats.py` (`H_GATE`, `LINEAR_PLANT_BOUNDS`, `planted_mdl`), `extended/three_way_h3a.py`,
  `extended/wave42.py` (`HORIZONS`, `limit_z`, the output's `power` and ledger blocks), `extended/wave42_r2.py`
  (`headroom`), and `scripts/h3a_run.py` (`PART_ROLES`).

**Runs (light, nothing written in the tree).**
- `h3d_plan.py` ran. Its output equals Appendix A (l.455-512) line for line once line endings are normalised.
- `tests/test_h3d_draft.py` ran with no cache and no bytecode: 37 passed and 1 skipped (the F-13 disjointness test).
- `wave42.HORIZONS` printed.

**What I did not do.** I read no bar, no held-out outcome and no NQ from 2026-07-17. I read no result file. The brief
asks for a ruling on the seed reading and on two disclosures; it suggests no answer, so there was nothing to discount.

## Verdict: **must be re-declared** (BLOCK)

The revision answers all eight first-read blocking findings in substance and all eleven minors. One of them, B-6, is
answered only in part. The remedies bring in four new blocking defects, all in D3's gate and its seed layout:
- **N-1.** The whole-pipeline simulation has no seed or history layout. One history key serves both of a world's
  histories, and the pass line's coins can be the search stages' coins.
- **N-2.** D3's rate rule treats 20 seed sets on each of 10 histories as 200 independent draws.
- **N-3.** D3's rule fails a test that is properly powered. It applies Bonferroni across an intersection, and it
  decides E-015's clause by a lower bound on a rate that W42-R2 builds to sit at pi\*.
- **N-4.** `h3d_seeds.check` cannot tell one H3-D stream from another inside a role, kind and part.

Two corrections to my own first read: B-2's remedy asked for Bonferroni over the deciding lines (half of N-3), and it
did not flag the replicate structure (N-2). Both are my errors, and the draft copied them.

## 1. The first read's findings, checked against the text

| finding | status | where (draft lines unless named) |
|---|---|---|
| B-1 held-out structure | **answered** | l.101-109: N from R-6, E_h the first `power.test_starts[h]` sessions, (Y) from the held-out calendar's dates, no purge and the reason why; l.174: `n_sessions` = N; l.175: S2 at N sessions. (The gate's horizon is not among R-6's keys: n-4.) |
| B-2 the deciding rule | **answered in form; the rule chosen is defective (N-2, N-3)** | l.252-259: the deciding set named, at delta\*, CP lower bound, P2 and the grid beside, the monotone MDL; l.218 and `h3d_seeds` l.46-52: floors on draws; l.270-272: the full-J check deciding; l.273-274: `J_needed_within_declared` |
| B-3 the laxity stop's power | **answered** | l.169: J' = `three_way_h3a.J_PRIME`; Appendix A l.457-463: n = 400 and 200, the flagged counts and multiples printed; l.183 and l.211-212: the lax control, deciding at 0.05 and 0.01 by the printed rule; l.260-262: the plant at 0; l.306: an unflagged control fails D1 |
| B-4 the headroom form | **answered; the E-015 reading's rule is N-3** | l.263-268: `wave42_r2.headroom` recomputed from the output's own fields (its signature, l.190-191 of `wave42_r2.py`, takes exactly the inputs named), `headroom_needed` not used, E-015 simulated and deciding |
| B-5 designs and arms | **answered** | l.117-121: one S1 stand-in, the other baselines on S2 only; l.194-204: every arm on each class (13 on S1, 16 on S2) |
| B-6 the pipeline | **partly** | l.275-288 declare the competitors, the plant, its neighbours, the stages, R and the rule, plus a reduced form. They do not declare the seed and history layout, the reduced form's random draws, the embargo, or which F-13 build runs the stages (N-1). |
| B-7 the seed items | **answered** (the guard is weaker than stated: N-4) | l.340-367 and `extended/h3d_seeds.py`: no frozen file edited, every use declared with ranges, overlap refused at import; l.362-364 and l.181: P3's pools under `h3d_coins` in D3 at their own history words, one pool for every bisection step, epsilon per history |
| B-8 the F-13 circle | **answered** | l.153-154: F-13 by path and pin row; l.172-173: n_min, the quantile and the minimum stated as H3-D's own values; l.374: refusals; test l.230-235: no F-13 hash in the text. (n-2 on H3's own wording.) |
| m-1 note line numbers | **answered** (one more departure: n-3) | l.61-63; l.167. I spot-checked the cited lines against the pinned note (l.338, 466-478, 487, 604, 614-618, 675, 682, 697, 703, 723-729, 741, 766, 781) and all hold. |
| m-2 section 19 | **answered** | l.404-412. The drafter's statement that it opened no H4-B reading cannot be checked from the record. |
| m-3 | **answered** | l.174 |
| m-4 | **answered** | l.173 |
| m-5 | **answered** | l.92 (`wave42.VERDICT`, l.47 of `wave42.py`) |
| m-6 | **answered** | l.171 |
| m-7 | **answered** | l.243-244, l.392 (a build rule with its test; the runner is not built) |
| m-8 | **answered** | l.297, l.365; Appendix A l.493-495 |
| m-9 | **answered** | l.124-128 |
| m-10 | **answered** | l.26, l.290-292, l.360-361 |
| m-11 | **answered**, except the never-read pattern (n-12) | l.149-150; test l.223-227 |

## 2. New findings: blocking

### N-1 (blocking): the whole-pipeline simulation has no seed or history layout, so its pass line can reuse the selection's coins

**Where.**
- Draft l.275-288: "a world being an S2 history at the search calendar's shape for the search-year stages and one at
  the held-out structure for the pass line"; the competitors "read on disjoint seed sets"; the reduced form's draws
  "from the normal law".
- `h3d_seeds.py` l.141-143 and Appendix A l.501-503: `pipeline histories`, `pipeline coin` and `pipeline enforce`
  each cover history [50, 250) with **no seed-index range**.
- `PIPE_HIST` (l.75) gives each world **one** history word.

**The evidence.**
- A history key is `[seed, 1, part, history]` (`three_way_keys.KEY_KINDS`, l.50). A world's two histories (one at
  the search calendar's shape, one at the held-out structure) therefore have one key and one stream. Drawn the
  natural way, the held-out-shaped history is a prefix of the search-shaped one.
- A coin key is `[seed, 3, part, history, seed_index, start, underlying, moment, draw_kind]`. On one history word,
  any pass-line unit at the same seed index, start and moment as a search-stage unit reads **the same uniform**.
- Nothing declares the seed-index blocks of the screen, the deciding size, the competitors, the plateau neighbours
  and the held-out pass line. In F-13 these are separate roles: `survey_topstep_coins` for the search years, with
  `INDEX_RANGES`, and `survey_topstep_heldout` for the held-out test (wt/wt-fs2 `survey_seeds.py` l.27-37, l.63).
- The reduced form's normal draws have no declared use. `h3d3_plants` draws only `plant` keys, and no pipeline plant
  use exists. If the D-probe's row picks the reduced form, the runner must either refuse (and l.288 says "the
  pipeline is never dropped") or add a use after the pin.
- F-13 asks for the pipeline "under the horizon embargo" (cf0de24 l.859). The draft does not say whether a world's
  two histories are independent draws or one contiguous resample, which would need the 504-session strip.
- "The stages are F-13's search-year stages as its built code runs them" (l.280-282) names no build commit. R-9
  checks F-13's text against its row, not F-13's code.

**The failure it allows.**
- A builder keys the pass line at the world's history word and starts its J seeds at index 0, as the screen does.
  The planted design is carried through the screen because its coins were lucky, and at the pass line it reads the
  same lucky coins again.
- The pipeline rate is then overstated, and D3's thirteenth clause passes a pipeline whose power with independent
  held-out coins is lower. This is B-1's failure (power printed that the held-out test will not have), now inside
  the pipeline.
- Nothing in `h3d_seeds.check` refuses this: every such key lies in `pipeline coin`.

**The remedy.**
- Declare in `h3d_seeds` named uses for:
  - each world's two histories, at separate history words, stated as independent draws (or as one contiguous
    resample with the embargo strip, stated);
  - the search-stage seed-index blocks (screen, deciding size, rounds), the competitors' and the neighbours'
    disjoint blocks, and the pass line's J seeds in a block disjoint from every search-stage block;
  - the reduced form's normal draws, for example `h3d3_plants` plant keys in D3 at plant ids from 2, history = world.
- Make R-9 also carry F-13's pinned build commit, with the runner refusing unless the stage code it imports equals
  that commit's.
- Print the layout in Appendix A.

### N-2 (blocking): D3's deciding bound treats clustered draws as independent

**Where.** l.218 and l.252-255 ("each over at least `D3_N_MIN` draws ... one-sided Clopper-Pearson"). `h3d_seeds`
l.44-46 sets D3 at 10 histories a class x 20 seed sets of J = 200 draws. The full-J check (l.270-272) uses 5
histories x 20 sets.

**The evidence.**
- A pass rate's 20 draws on one history share that history's schedule, volatility path and trade count, so power
  differs from history to history.
- The count's variance is 20 sum_r p_r (1 - p_r) + 20^2 sum_r (p_r - p-bar)^2, summed over the class's 10 histories.
  Clopper-Pearson at n = 200 assumes only the first term.
- The quantity the gate stands in for is the power averaged over the history law: the held-out history is one draw
  from it. Any spread of p_r makes the bound anti-conservative for that average. With between-history spread the
  effective n falls toward the 10 histories.
- D1 is not affected. When the rule is conditionally valid on every history, each history's rejection probability
  is at most the level, so D1's pooled count is stochastically below Binomial(n, level), and its stop's false-stop
  bound holds.
- The pipeline (200 worlds, one replicate a world, l.275) is not affected either.

**The failure it allows.**
- Ten sampled histories that happen to be favourable lift the pooled count past the smallest passing count of 175
  (Appendix A l.464), while the power averaged over histories is below pi\*. D3 then passes a line at a far higher
  error rate than the nominal 0.05 / 13.
- In the other direction, the full-J check's 99 % interval is too narrow, and it fails a correct formula more often
  than 1 %.

**The remedy.** Make the history the replicate:
- 200 histories of one seed set each for every deciding rate, as the pipeline already does. The journey count is
  unchanged, and the D-probe prices the extra schedules.
- Or a bound valid for clusters, declared now.
- Apply the same to the full-J check.
- State in the text that D1's pooling is valid by stochastic dominance and D3's is not.

### N-3 (blocking): the gate fails a test that is properly powered, and the text prints only the per-line strictness

**Where.**
- l.253-255: each of the 13 rates passes at "confidence 1 - 0.05 / 13 (Bonferroni over the 13)".
- l.266-268: E-015's equal design "passes every limit together ... at the rate rule above".
- Appendix A l.464. `wave42.limit_z`, l.578-581 of `wave42.py`.

**The evidence.**
- **The intersection.** The gate passes only when every one of the 13 passes. A false gate pass (gate passes while
  some line j is below pi\*) needs line j's own bound to clear pi\*, which has probability at most its level. Each
  line at the full 0.05 therefore bounds the gate's false pass at 0.05. This is the intersection-union principle
  that CHARTER 3.8 (b) applies to the baselines. The Bonferroni split buys no error control and makes every line
  stricter. My first read's B-2 remedy asked for this split. It was wrong.
- **E-015's clause fails by construction.** W42-R2 places each limit at the headroom `limit_z(n_L)`, which gives
  each limit 1 - (1 - pi\*) / n_L. A design equal to the best baseline then passes every limit together with
  probability **at pi\* plus the split's slack** (and the slack of sd\* over the best baseline's own sd).
- D3 requires the one-sided lower bound of that same rate to be at least pi\*. By Appendix A's own line, that needs a
  true rate of 0.8719 to pass half the time and 0.8908 to pass with probability 0.8. The clause therefore fails
  unless the slack happens to carry the true rate there. This is E-015's condition (a limit so strict that a design
  equal to the best baseline fails it) moved into the gate.
- **The joint operating characteristic is not printed.** l.256-259 and Appendix A print one rate's pass
  probability. The gate needs all 13, plus the two size controls, the full-J check (a 1 % false fail by itself), the
  limit consistency and the seed check. Under independence, 13 lines each at the true power Appendix A prints for a
  0.8 pass probability pass together with probability 0.8^13. Positive dependence between the lines raises that, but
  the text gives no figure.

**The failure it allows.** A test whose power at delta\* clears pi\* on every line, with limits set correctly, fails
the gate most of the time. F-13 is then closed on "a recorded calibration" that says the test is underpowered when it
is not (l.289-290; F-13 section 9). That is a wrong result, and the kind a strict rule must be shown not to produce.

**The remedy.**
- Decide each power line at one-sided 0.95 (intersection-union).
- Decide E-015's clause by a rule an equal design at exactly pi\* passes with a declared probability. For example,
  fail only when the rate's one-sided **upper** bound at 0.95 is below pi\*, or read it at its point estimate as
  F-13 cf0de24 l.865-866 words it.
- Have `h3d_plan.py` print, as declared arithmetic, the gate's joint pass probability at declared true powers (pi\*,
  Appendix A's 0.8 point, and above), and its total false-fail budget when every clause is right.
- State the effective power the gate demands beside pi\*.

### N-4 (blocking): `h3d_seeds.check` does not bind a key to the stream that draws it

**Where.** `h3d_seeds.py` l.208-215 (`check(role, kind, part, fields)` returns whichever use holds the fields). Draft
l.343-346: "H3-D's runner calls `h3d_seeds.check` on every key's fields before any draw". The module docstring, l.9-12:
"so no two of H3-D's streams share a key".

**The evidence.**
- The uses of one (role, kind, part) are disjoint (`validate`, l.172-192; the planted clash in the test at l.302-312
  is refused). So each key lies in at most one use.
- But `check` is never told which use the runner means to draw. Two streams drawn in **one** use's range both pass.
- The test at l.327-334 checks only the declared ranges, not a runner's keys.

**The failure it allows.**
- A builder keys P3's bisection pool at coin history word r (D3's history) rather than `P3_POOL_BASE + r`, at seed
  indices below 40000. Every key passes `check`, as "D3 S1 arms coin" or "D3 S1 E-015 coin".
- Epsilon is then fitted on the very coins on which D3 reads P3's pass rate. On the test's own seeds the plant's
  realised difference is pinned at delta\* and its noise removed, so P3's power is overstated.
- The pipeline's streams (N-1) are not separated at all.

**The remedy.**
- `check(use_name, role, kind, part, fields)`, refusing unless the key lies in the **named** use.
- A runner registry mapping each stream to exactly one use name, each use named by one stream.
- A mutant test: D3's arms drawn in P3's pool range, and P3's pool drawn at history r, each refused.

## 3. New findings: minor

- **n-1 (minor): E-314's items are cited by the wrong numbers.** The draft cites E-314 (1), (2), (4), (6), (7) and (9)
  (l.26, 30, 139, 167, 172-173, 178, 388, 400, 404, 421-423). The rulings are E-314 (3)(a) to (i); E-314 (4) is the
  seed module. For example, l.172-173 cite "(4)" for n_min's ownership, which is (3)(d). Renumber them, or say that
  section 20's (1) to (9) map to (3)(a) to (i).
- **n-2 (minor): H3's own text puts n_min's and the gate quantile's values in CHARTER 3.9's row** (H3 l.148, l.151:
  "fixed in CHARTER 3.9's row, an input of H3-D's text"). The draft cites those lines as the source and calls the
  values H3-D's own. Say that E-314 (3)(d) moves them, and that F-13's pinning row (CHARTER 3.9's) cites H3-D for
  them.
- **n-3 (minor): a second departure from the pinned note is unstated.** The note's 6.1 l.781 has "H3-D applies 2.2
  (b)'s smaller-J rule ... and fixes J and m". The draft states the departure from 4.1 l.682 (l.167) but not this
  one. Name it beside l.167-168.
- **n-4 (minor): the gate's horizon has no R-6 key.** `wave42.HORIZONS` is (63, 126, 252), and `power.test_starts`
  holds only those, while H_g = `three_way_stats.H_GATE` = 504. l.103 says "the runner refuses a horizon with no
  key", which read literally refuses the long-run gate. State that the gate's starts are the first N - H_g + 1
  sessions (`complete_starts`, as l.173 already counts them) and that the refusal covers dimension and limit
  horizons only.
- **n-5 (minor): P1 under a clipped composite.** l.203-204 say "P1 is linear on the equal design's terms". H3's
  pinned P1 row and `three_way_stats.planted_mdl` (l.550-557) refuse the linear form for a clipped composite, which
  runs the plant through the bound (`planted_rates`). The draft's own l.186 expects R-2 to be able to clip. State
  that P1 follows H3's P1 row: linear only on unclipped terms, otherwise `planted_rates`.
- **n-6 (minor): the full-J check's sigma.** `power.pair_sigma` is a per-baseline dict, each value capped at 1
  (`wave42.py` l.770, `sig[b] = min(1.0, s)`). Name the entry: the best baseline's. Also state that
  the check tests 2.5's formula and S1's fidelity to the best baseline together, since the observed rate is the S1
  stand-in's and the formula's sigma is H4's.
- **n-7 (minor): the F-13 disjointness test cannot fail once F-13's module lands.** The test (l.337-342) collects
  only module-level ints above 10^6 from `extended.survey_seeds`. On wt/wt-fs2 that module holds its seeds in the
  dict `ROLES` and the frozenset `BLOCK`, so the set is empty and the test passes vacuously, and it has no planted
  control.
  - I checked by reading that F-13's block is disjoint today from H3's and H4's, and F-13's own `collisions` and
    `check_disjoint` (wt/wt-fs2 `survey_seeds.py` l.136-151) refuse a shared seed, role or part. So no wrong result
    follows now, which is why this is minor.
  - Fix: read `F.BLOCK` against `three_way_seeds.BLOCK` and `H4_BLOCK`, add a planted control, and list the check
    among section 16's refusals (runs do not run tests).
- **n-8 (minor): one edit is not listed.** The revision widens `tests/test_three_way_design.py`'s `DECLARED_USES`
  with the draft's two names, so the block's literals may sit in the draft's seed table. That file is not among H3's
  nine build files (`h3a_report.H3_BUILD_FILES`), and H3's own draft had the same edit (BUILD_W32_H3). Section 17
  should still list it.
- **n-9 (minor): the switch to the reduced form has no threshold.** "Above what split slots can run" (l.283-284)
  never binds, because splitting always fits unless one indivisible slot exceeds `PART_CAP_H`. So the choice is the
  lead's. It is cost-only and comes before any D outcome (l.287, l.382), which is why this is minor. Declare a
  machine-time threshold.
- **n-10 (minor): an assumption that carries the money is not stated beside the gate.** The competitors are the best
  baseline on disjoint seed sets (l.277-278), so every competitor has the best baseline's sd and history response.
  Real survey cells with fewer trades are noisier, and noisier competitors win more selections by luck. State it
  beside the pipeline's rate, and report the power per stage, as F-13 cf0de24 l.864 asks ("per stage and in all").
- **n-11 (minor): D2's shortcut and its full-J check have no seed ranges.** `D2 S1/S2 coin` fix no seed index. If
  the shortcut's 500-seed pool and the full-J run share seeds, the shortcut's printed error is understated. It
  decides nothing, but declare the ranges.
- **n-12 (minor): m-11's pattern is still loose.** `UNREAD` (test l.56) still accepts any sentence containing "never
  read".

## 4. The seed reading the drafter asks to be ruled

**The claim.** The frozen `three_way_seeds.ROLE_USE` (l.109-118) and `check_use` (l.196-232), which `seed_key`
applies (l.81-86), let `h3d_histories` draw only in D1, D2 and D3 and `h3d_coins` only in D1 and D3, so no new part id
can be added without editing the file. Topstep's H3-D therefore keeps D1 to D3, and every other firm takes a new seed
block in its own module.

**Can an H3-D key equal an H3-A key?**
- Every key starts with its role's seed and its kind's tag (`KEY_KINDS`, l.49-56). Each kind has a fixed length, the
  tag is nonzero, and every word is below 2^32, so neither the shorter-key collapse nor the split-word problem
  applies.
- The four deciding seeds are drawn under no H3-A part: `ROLE_USE` confines them to D1-D3, and `h3a_run.PART_ROLES`
  (l.167-168) lists only `h3a_histories` and `h3a_coins`.
- A3's role is drawn by nothing so far (`PART_ROLES["A3"] = ()`, with the comment citing E-295 (b)), so A3's uses are
  fresh.
- H3-D's smaller-J key (`h3d3_plants`, plant, D3) differs from H3-A's `SMALLER_J_REPORT` (`h3a_histories`, plant, A1)
  in its seed word and its part word.
- **One deliberate equality:** the stress's uses (`h3a_histories` and `h3a_coins` in A1 at history 0, seed indices
  [0, `SEEDS`)) are A1's own history-0 keys. That is the declared pairing with A1's base: H3 l.139 and l.185 put the
  stress in A1, and the draft says so at l.185. It is the only shared key. It decides nothing and is disclosed, and
  its history was chosen after A1's outcomes (l.410-412).

**Can two H3-D uses share a key?**
- By declaration, no. I checked each (role, kind, part) group in Appendix A l.470-512 against `overlap` (l.160-169),
  and all ranges are disjoint. `validate` refuses an overlap at import.
- In practice the guard does not bind a draw to its use (N-4), and the pipeline's streams share one use (N-1).

**Were the D parts reserved for this stage?** Yes. H3 section 15 (the seed table, and "The H3-D roles ([the four seed values are
withheld here by the lead: the seed-block guard, `tests/test_three_way_design.py`]) ... draw only under H3-D's text") and `three_way_seeds.PARTS` (D1 = 7, D2 = 8, D3 = 9) reserve them for
H3-D. H3 names no firm, so the first H3-D is the natural owner.

**Is any frozen file edited?** No:
- All nine `H3_BUILD_FILES` are unchanged against master.
- `three_way_seeds.py` is unchanged.
- The one shared test file edited (n-8) is not frozen by H3's pin.

**Ruling proposed: sound.** It is a reading of E-314 (3)(i): "part ids of its own" is read as "keys of its own".
Another firm's H3-D gets distinct keys through a new seed word. That is stronger than new part ids under the same
seeds, and it needs no edit to a frozen file. One condition: `three_way_keys.seed_key` guards provenance only for
H3's and H4's blocks (`in_block`, l.235-238 of `three_way_seeds.py`). So the new module must carry its own issuer,
role check and disjointness refusal, as `survey_seeds.py` does on wt/wt-fs2.

## 5. The drafter's two disclosures, and the skipped test

- **"A rate passes with probability 0.8 only at a true power near 0.89."** This is stated honestly **for one rate**:
  Appendix A l.464 prints 0.8719 and 0.8908, and l.256-259 add "a line at true power exactly pi\* fails it most of
  the time".
  - It is not stated for the gate, which needs all 13 together (N-3).
  - It is not stated for E-015's clause, where W42-R2's construction puts the true rate at pi\* plus slack, so the
    clause fails by design (N-3).
  - It is also presented as strictness only. Because of N-2 the same bound is anti-conservative between histories,
    so the per-rate figure can overstate the gate's strictness in that direction.
- **"The cost is unknown until the D-probe."** This is stated honestly (Appendix B l.516-520; l.296-300). It is not
  a validity defect. Two notes:
  - Splitting always fits, so "a part that cannot fit by splitting fails the gate" almost never binds, and total
    machine time has no bound in the text (n-9).
  - The D-probe writes no outcome column (l.297), so the split row and the reduced-form choice are made blind to
    outcomes.
- **The F-13 disjointness test skipped until `survey_seeds.py` lands.** This is acceptable before H3-D's pin, but
  only with the fix:
  - The real disjointness holds today. I checked it by reading, and F-13's own module refuses a collision.
  - As written, the test would pass vacuously once the module lands (n-7).
  - Since H3-D runs after F-13's pin, put the check among the runner's refusals rather than relying on a test that
    runs runs never execute.

## 6. What I tried that found nothing

- **The hash.** The draft's LF sha256 equals the brief's. H3's and the pinned note's hashes equal their rows'.
- **Appendix A.** It equals `h3d_plan.py`'s output. The counts in section 8 (12, 120, 8, 4, 8, 13, 2, 6, 24, 4, 91,
  6, 15 and 2; arms 13 and 16) are the products of the declared constants.
- **The run-time keys.**
  - `delta_star.value`, `power.*`, `null_journeys.floor.value`, `test_starts_source.sessions`,
    `held_out_read_ledger.file` and `.sha256`, and `search_starts` exist in `wave42.py` (l.647-653, l.780-788).
  - `limits.h4_seeds`, `sd_star`, `baseline_values` and `headroom_needed` exist in `wave42_r2.py`.
  - The headroom recomputation's inputs match `wave42_r2.headroom`'s signature.
- **Look-ahead.**
  - S1's v(t) is read on bars closed before the session.
  - S2's joins read the resampled sessions before the join, and under the mirror the mirrored ones.
  - The (R) split is at a search-year median.
  - The S1 fit reads no P&L.
  - I found no feature at an alert time computed from a later bar.
- **The held-out years.**
  - The only read is the calendar's dates through R-6's file and sha256, entered in the ledger (l.104-106).
  - The runner's `Plan` and `refuse_held_out` refusals are cited.
  - There is no `heldout_*` read, no judged-block read and no read of the confirmation window.
- **Choices after outcomes.**
  - The revision's new choices (`LAX_FACTOR`, the deciding levels taken from the printed flag probabilities, D3's
    sizes, `PIPE_R`) come from declared arithmetic only.
  - The S1 fit's design comes from R-5 at run time.
  - Section 19 lists the choices made while H4-B existed.
- **The level and the verdict's settings.**
  - alpha = 0.05 / (13 x 14), with the lookups from k = 14 to 20.
  - 0 % denial, placement off, Focused Trader Program off.
  - The gate at 25 % denial with 0 % beside, its quantile over coin seeds, and the complete-start minimum counted.
- **The intersection-union test over the baselines on S2.** It is at the full level, each baseline paired on D3's arm
  seeds.
- **The dependence statement.** It has E-312 (2)'s words. D1's stop is a union bound, valid under any dependence.
- **D1's pooling.** It is valid by stochastic dominance under a rule that is conditionally valid (N-2's contrast).
- **The trade-lift line.** None (section 6).

## 7. What I could not check

- The D parts' cost, and whether N-2's remedy (200 histories a rate) fits. That needs the D-probe, which needs the
  runner, and neither is built.
- The W42-R2 values (Q-189 has not run). In particular, whether sd\*'s slack would carry E-015's true rate to
  Appendix A's 0.8 point. It would be a coincidence of the values, not a property of the rule.
- Whether the drafter saw the H4-B readings: there is no record.
- The size of the history-to-history spread of power that N-2 depends on. A light synthetic check on S1 stylised
  histories, run on the existing H3-A machinery under the `tests` role, would measure it: 10 histories x 20 seed sets
  of a planted pair, the per-history rates' spread printed. It costs minutes. I did not run it, since it would draw
  under a run's part.

## Verdict: **BLOCK** (must be re-declared)

N-1 to N-4 change declared rules: the pipeline's layout, D3's replicate unit and its levels, E-015's deciding rule,
and the seed guard's interface. Each could make the gate's result wrong: N-1 and N-2 a false pass, N-3 a false fail,
N-4 a hidden reuse of seeds. This was the last cycle, so the next step is the operator's (E-207 (2); E-314 (2)).

**Proposed decision row:**

| E-NNN | 2026-11-29 | **H3-D's draft text 2 (wt/wt-h3a f50b351, LF sha256 b1bacaafadcb37c188f5b5441b469ec351c4b84a4153438e59d53420ec0f417e): the red team's second read BLOCK, cycle 2 of 2 spent** (scratchpad `lead/H3D_DRAFT_REDTEAM_v2_2026-11-29.md`): B-1 to B-5, B-7, B-8 and every minor answered, B-6 in part; four new blocking -- the pipeline's seed and history layout undeclared, its pass line able to reuse the selection's coins (N-1); D3's Clopper-Pearson bound over 20 seed sets on each of 10 histories, anti-conservative between histories (N-2); a Bonferroni split over an intersection and E-015's clause decided by a lower bound on a rate W42-R2 sets at pi\*, so the gate fails a properly powered test (N-3; the first read's B-2 remedy in error on the split, recorded); `h3d_seeds.check` not binding a key to its stream (N-4); twelve minor; the seed reading ruled sound (Topstep's H3-D keeps H3's D1-D3, another firm a new seed block in its own module with its own issuer, role check and disjointness refusal; "part ids of its own" read as "keys of its own"); the F-13 disjointness test to read `survey_seeds.BLOCK`, with a control and a run-time refusal; the two disclosures honest per rate and per cost, not for the gate's joint pass; the corrective round goes to the operator under the two-cycle rule. | The note; E-279, E-283, E-296, E-312, E-313, E-314; `prereg/H3_three_way.md`; F-13 cf0de24 l.848-870; wt/wt-fs2 `survey_seeds.py`. |

# Red-team read of F-13's draft fills (Q-234), before the pin

**Target:** `prereg/DRAFT_F-13_topstep_survey.md` at wt/wt-fs1 `fb654d6`. I read the whole text and its fills
(`git diff cf0de24 fb654d6 -- prereg/`), plus `tests/test_f13_draft.py`. I checked them against the merged build on
master since `701c96c` (E-324): `extended/survey_parts.py`, `survey_runner.py`, `survey_replay.py`, `survey_playbook.py`,
`survey_route.py`, `survey_seeds.py`, `survey.py`, `levers_terms.py` and the plateau engine `extended/plateau.py` they
call. I also read the rulings E-311, E-313, E-315, E-317 and E-321 to E-324, and the earlier F-13 reviews. Read on
2026-11-30, light only: no bars, no run lock, no held-out or confirmation-window read, and no seed value quoted.

**Scope:** the brief set aside three points the lead has already ruled: B-I3 as an identity at `VENDORED_D318`, the
done/owed status of the head list, and item 3's owed reading call. I left them alone as scope only, not as conclusions.
The brief hinted at no answer.

## Verdict: must be re-declared (BLOCK)

There is one blocking finding. The plateau rule as built rejects whole classes of declared designs as finalists, and
the declaration does not say so. These classes include every design with an RL3 component and every single-component
design, so the early look's own cell can never be carried. The power gate the text promises does not model this. The
fix changes a declared rule (section 7's plateau row and section 9's gate), so it needs a full re-read. There are four
minor findings.

## Blocking

### B-1. Any lever whose neighbours are all refused or inert makes the plateau reject the candidate. The declared space builds in such levers, so whole classes of designs can never be finalists.

**Where:**
- Draft section 7, line 831 ("accepted when every neighbour read holds, at least 4 are read and every steppable lever
  has one; an inert neighbour counts for nothing").
- Draft section 9, line 934: the power gate "simulates the whole selection pipeline ... the plateau ... the planted
  design's neighbours planted with it".
- `extended/plateau.py`:
  - 359-360: a lever counts as `unsteppable` only when no neighbour was generated at all.
  - 473-477: a neighbour the space refuses is recorded and skipped.
  - 486-489: inert neighbours are dropped, then `per_lever` counts only the neighbours left.
  - 512-517: `thin` means fewer than `min_per_lever` were read, and that rejects the candidate.
- The survey-spec block sets `min_per_lever: 1` (line 788).

**The mechanism.** A lever is "steppable" in the code as soon as a neighbour can be generated, even if the space
refuses it. So any lever whose generated neighbours are all refused by the space (or all inert) gets
`per_lever = 0`, and the candidate is rejected with the reason "levers with fewer than 1 read". The declared space has
several constraints that make this happen in every case, regardless of the readings. I checked this on the build's own
test space: `survey_parts.make_space` at the declared parameters, with S1 stood in by `tests/survey_route_world.py`,
run through `plateau.neighbours` and `Space.check`, synthetic only, no bars. Each class below always has a lever with no
neighbour the space admits:

| candidate class | the lever that gets no admissible neighbour | why the space refuses its neighbours |
|---|---|---|
| any design with an RL3 NY AM component | `ny_am.0.first` | its window must hold the 09:00 CT live slot, so `first` <= 30, and must not start inside the closed 08:30-08:59 window, so `first` >= 30. Step -1 hits the closed window, step +1 hits the "rl3 live" rule (`search_space.py` 1109-1120, 1210) |
| a design with a P-14 NY AM component and `first` != 30 | `ny_am.0.T1` | its only other cell, `rl3`, keeps the window, and RL3's live rule refuses it |
| any single-component design | that slot's `.on` | turning it off leaves no component: "no component is on" (`search_space.py` 558) |
| A12 above zero | A10 and A4 | `house_stop`/`house_zero` with A12 > 0 is refused (`survey_parts.uncrossed`); so is A4 `naf` with A12 > 0 |
| A10 `house_stop` or `house_zero` | A12 | A12 - 1 is outside the range and A12 + 1 is refused by the cross |
| A4 `naf` | A12 | A12 - 1 is outside the range and A12 + 1 is refused (`naf` with Back2Funded) |

A seventh class depends on the readings. E-324 (2) confirmed that inert neighbours count toward neither the share nor
the per-lever minimum. So a candidate with any lever whose every neighbour has an identical journey is also rejected.
Plausible examples are A8 when no pass ever waits, A11 when the budget never binds, and A6 when the seat count never
binds. A lever that moves nothing is a flat direction, which is the opposite of a spike. The text never states this
consequence.

**The failure it allows.** Take RL3's base cell, the cell Q-213's early look read: NY AM `rl3` only, A4 `standard`,
A10 `replace`, A12 0. Give it a re-read on which every readable neighbour holds. The plateau rejects it on
`ny_am.0.first` and `ny_am.0.on`. So:
- **Finalists.** The survey can only ever carry designs with at least two components, no RL3, NY AM either off or P-14
  at `first` = 30, A4 `standard`, A10 `replace`, A12 0, and no wholly inert lever. That is a large, undeclared narrowing
  of a space whose sections 3 and 4 say RL3, A4, A10 and A12 are searched.
- **Rounds.** The surrogate and the rounds will still spend cells on these regions and may rank their best designs in
  the top 4. The search can then close with no finalist even though a design better than every baseline exists in the
  space.
- **Power gate.** Section 9 requires the gate (item 9, H3-D's) to model "the plateau" with neighbours "equal to it in
  expectation". A synthetic world without these constraints would report power for a pipeline the survey does not run,
  so the go row's power condition would be met on a model that is not the rule. This is the same class as "a check that
  cannot fail" (memory: check the power of strict rules).

None of this favours a false pass. It changes which designs a declared rule can carry, and it falsifies the power the
go row relies on.

**Remedy.** This changes a declared rule, so a full re-read follows. Before the pin, choose one of these and declare
it in section 7 and the spec:
- (a) a lever whose generated neighbours are all refused by the space, outside the range, or inert is reported as
  `unsteppable` for that candidate and does not count toward `min_per_lever`. This is a change to `plateau.py`, a
  deciding file, with a test.
- (b) a refused step is repaired along the constraint, for example the partner lever moved to its nearest admissible
  cell (A10 to `replace` when A12 steps up; the window moved to RL3's live slot when T1 steps to `rl3`), with the repair
  rule declared.
- (c) the restriction is declared openly: the classes above are named as never carriable, the space is narrowed to
  match before the survey, and the cell count and k_max are recounted.

Whichever is chosen:
- Section 9 states that the gate models the rule as built: constraint-refused, outside-range and inert neighbours, and
  single-component and RL3 designs among the plants.
- The lead re-rules or restates E-324 (2)'s per-lever reading for inert levers, with its consequence written in the
  text.
- A refusing synthetic test feeds `plateau.check` a fake `evaluate` that returns identical per-seed values for every
  neighbour (a perfect plateau). It runs on the six structural classes above plus one design with a wholly inert lever,
  and each must be accepted under the declared rule. A mutant that restores today's thin rule must fail it. This is
  light: synthetic, the build's tests' role, seconds.

## Minor

### m-1. The text has no rule for a promotion whose promoted cells all fail the gate at the deciding size

Draft section 6, lines 685-690. The text says the rounds 5 to 8 surrogate "needs at least one deciding-size reading,
which one promoted cell gives". The gate's keys vary with the seeds and starts (realised risk and the pair share are
read per unit). So a cell that passed the floors at the screen can be refused at the deciding size, where
`survey.promote` drops it (`except _Refused: continue`). If every promoted cell is dropped, `ctx.readings` is empty and
`proposer.propose` raises `ProposerRefused` ("a limit ... needs that measure's readings", `proposer.py` 187-188).

**Remedy:** name the close: `every-design-failed-a-gate` at the deciding size, recorded like the round refusal at
line 743.

### m-2. The worker's edit to the gatekeeper note is correct but leaves no trace in the note

`git diff 701c96c fb654d6 -- docs/reviews/F-13_GATEKEEPER_2026-11-29.md` touches only the "Seeds by role" block,
lines 91-101:
- Each literal is replaced by its role name.
- I checked every mapping against `extended/survey_seeds.py` `ROLES`: the tests' seed, SEED-0 to SEED-4, H3's roles
  for SEED-5, and the four spares `survey_topstep_spare_6` to `_9`, with SEED-6 the first spare. All are right.
- The heading gains a parenthetical ("each named here by its role ..., its value only in the declaration and that
  module"). No other line changed.

The note is a record of a read, and the change is silent.

**Remedy:** add one line to the note saying the seed literals were replaced by role names on wt-fs1 at `fb654d6`, with
no other change, so that `tests/test_f13_draft.py::test_the_block_nowhere_else` holds. Master's history keeps the
literals at `f905a50`, which is harmless: it marks the block as used.

### m-3. Section 12's "found nowhere else" search would now find hits the text does not list

Lines 1042-1050 describe a search dated 2026-11-27 that found no hit. Re-run today, as declared (`git log --all -G`),
it hits:
- the draft's own commits;
- `94f4d40`, which added `extended/survey_seeds.py`;
- `f905a50`, the gatekeeper note's first text.

**Remedy:** list these known, declared hits after the dated result, so that anyone repeating the search gets the
result the text states.

### m-4. The joint-cap difference is declared, but the text does not say which way it can cut

Section 1, lines 238-242. The R-schedule paragraph argues that difference "can make beating a baseline only harder".
The joint-cap paragraph makes no such claim, and the reverse can hold: a design may run more accounts at once than any
registered baseline (`max_total_accounts` None against H4's 5, `scripts/h4_rebaseline.py` 809).

**Remedy:** say so, and name what bounds it: W42-R2's `accounts_max_p90` workload limit. Labelled in section 16 as
the build's fill.

## What I tried that found nothing

- **The text matches the code:**
  - `survey_parts.HELD` equals `survey_runner.HELD_CELLS` on T7, A1, A2 and S5.
  - A8 `on` maps to `False` (`lockstep.py` 2100).
  - A4 prices come from `levers_terms`; A6 is set on both the path and the protocol; A11's month is 21 sessions; A3's
    `one` is `max_trades` 1 and `cap` is `consistency_cap_exits`.
  - A18 is conditional on A5 `standard`, and a Consistency design is refused unless it holds `elig`. A10 and A12 run
    through `levers_of`, with the cross refused by the space.
  - The joint cap is `max_total_accounts=None` in `job_args`.
  - `check_sizing` refuses anything but the registered rule with `room_cap` and `stand_aside`.
  - `causal_min_rpc` is the integer floor of `stop_caps()` times a micro's tick value. `arm_min_rpc` covers P-14's
    least rung, checked against the ladder, and refuses the other arms.
  - The keep rule is the point estimate, strictly above each baseline, with the z beside and never deciding
    (`survey.beats_baselines`).
  - The floors run in order before ranking, and the promotion and the two sizes are wired as section 6 states.
  - The cited line numbers (`survey_route.py` 811-829, `sizing.py` 180-187, `lockstep.py` 2100) hold.
- **The count:**
  - I recounted k_max by hand: 22 (S2, S3, S4, A3, A4, A5, A6, A7, A8, A10, A11, A12, A18) + 4 x 10 + 11 = 73.
  - `test_k_max_is_the_loaded_spaces` agrees, and `K_MAX_DECLARED` 75 bounds it.
  - 768 + 4 + 300 = 1072. The refused plateau neighbours are recorded as cells of the role `plateau:<id>`. Using the
    tolerance at k = 75 for every candidate is lenient for a candidate with fewer neighbours read, but it is declared,
    and the build prints its power against a spike.
- **Seeds and part ids:**
  - `survey_seeds.ROLES` holds the ten consecutive values in section 12's order, one role each, and `issue` refuses the
    spares.
  - `PARTS` (SV-T, SV-C) is checked disjoint from `three_way_seeds` at import, and the index ranges 0-15, 16-79 and
    80-83 are disjoint (`check_spec_seeds`).
  - The coin role draws only the `coin` and `enforce` kinds in SV-C. No seed is shared with `h4b_coins`, which is used
    for B-I3 alone.
  - A word-bounded `git grep` at `fb654d6` finds the block only in the draft and `survey_seeds.py`.
- **Look-ahead:**
  - `prepare` raises `trades_per_day` to the busiest day. That is a slot count (`lockstep.py` 1004-1016; the vendored
    `shared_days.py` 680 requires it), not a size.
  - T(d) reads prior sessions, and v\* is a search-year median, which CHARTER 3.6 (f) (ii) allows.
  - The `RESEARCH_ONLY` voids (`day_calendar.py` 341) are data-hygiene voids, applied to designs and baselines alike
    and reported beside.
  - The out-of-room threshold reads no day's trades.
- **Held-out and confirmation-window reads:**
  - `survey._check_output` calls `_held_out_first` before anything else.
  - The protocol's one block ends 2023-12-29 at horizon 0, and the spec binds the data files by sha256.
  - There is no `Judged-block reads:` line.
  - Nothing on the branch reads bars.
- **Selection after the fact:** section 16's fills row covers every change from E-313 to E-324. The A18 "smoke run"
  behind E-321 (3) was the build review's toy, not a search-year read.
- **Tests:** `tests/test_f13_draft.py`, 44 passed in 39 s (`OMP_NUM_THREADS=1`, a time limit of 900 s).

## What I could not check

- **The reading call `DesignRunner.__call__`** is owed, as already ruled. Its reader door, the baselines' arms, the
  gate keys, the stop-column check and a runner-level held-out refusal cannot be checked until it exists.
- **Items 9 (the power gate, H3-D's) and 10 (the m-8 experiment)**, BEA's calendar, and the W42-R2 values in
  section 7, which are still placeholders.
- **How often a lever is inert on real journeys** (B-1's seventh class). An experiment to settle it, not run:
  - Take the early-look cell and three Sobol designs from the declared space.
  - Read each one's design-wide axis neighbours on the screen protocol, about 22 neighbours each, about 90 screen-size
    readings.
  - Count the levers with all neighbours inert.
  - It is heavy (it reads the bars): one clean run under the lock, costed by section 6's per-unit formula. It needs the
    reading call first.

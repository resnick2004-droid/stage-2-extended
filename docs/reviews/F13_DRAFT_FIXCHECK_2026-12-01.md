# Fix check of F-13's draft (Q-234), after the red team's read of the fills

**Target:** `prereg/DRAFT_F-13_topstep_survey.md` on wt/wt-fs1 at `31ea1d1`, with the code the text now cites. I read
`git diff 47e81c2~1..31ea1d1`, covering:
- the fix round `47e81c2`: `extended/plateau.py` `lever_reads`, the unsteppable and unreadable classes,
  `tests/test_plateau_classes.py`, and the plateau row in section 7;
- the merge `7222767` of wt/wt-survey `a17d723`: `extended/survey_screen.py`, `extended/survey_reading.py`,
  `extended/stop_columns.py`, `extended/survey_seeds.py`, the wiring in `extended/survey.py`, and the two heavy identity
  scripts;
- the draft commit `31ea1d1`.

The earlier read is `docs/reviews/F13_DRAFT_REDTEAM_2026-12-01.md`. Its one blocking finding, B-1, was answered by
remedy (a), ruled in E-325 (3).

This is E-326's one fix check. A finding blocks only if it falls in one of the five classes. I read light only:
- no bars, no run lock;
- nothing from 2024 or later, no NQ from 2026-07-17, no held-out outcome;
- no seed value quoted here.

The brief listed four points to check. It hinted at no answer.

## Verdict: PASS (stands with readings)

B-1 is closed. The remedy opens no false pass. A candidate with no steppable lever is refused as unreadable. A spike on
any lever still live is refused, and I checked this in every one of the declared classes. The screen size feeds only
the promotion and rounds 1 to 4, never the ranking. Its indices collide with no other role or range, and its MDE
statement is right. The deciding-files line covers what the reading call loads. Nothing on the search path reads 2024
or later.

There are five minor findings and no blocking finding. None changes a declared rule or a number.

## Blocking

None.

## Minor

### m-1. "No safeguard is weakened" overstates the remedy

**Where:** draft line 920, section 7's plateau row: "every other lever keeps its full test, so no safeguard is
weakened: the rule removes only a rejection by construction, which carries no information about luck".

**What is right and what is overstated:**
- The inert half is exact. An inert neighbour's design arm equals the candidate's on every key
  (`survey.same_journey`). Its reading is therefore identical, and it would hold at any tolerance, so excusing a wholly
  inert lever cannot hide a spike.
- The refused half does weaken the plateau as a guard against overfitting the search-year history, though not against
  coin luck. The six classes are now carried, but read on fewer directions. A history peak that lies wholly along a
  direction the space forbids (RL3's `first`, A12 against A10 or A4, a slot's on/off) cannot be seen by any neighbour
  read.
- This opens no false pass of the verdict. The held-out test on fresh coin seeds and held-out years decides, and the
  plateau is not part of its size.

**Remedy (wording only):** replace the clause with something like: "no neighbour that could be read is excused; a
direction the space forbids cannot be tested by any plateau, and the held-out test, not the plateau, bounds the
verdict."

### m-2. The heavy identities' verdicts are not tied in the text to the runner commit

**Where:** draft line 1164 (section 12, "the heavy checks before the first screen read") and line 1235 (section 14
step 2, "Refusing before it: the identities on record as holding ...").

**The gap:**
- The text requires `identity/screen_identity.py` and `identity/stop_column_check.py` (and, as before, B-I1 to B-I3)
  to be on record before the first screen read.
- It does not say that their verdict counts only if no file they cover changed between the commit they ran at and the
  go row's runner commit.
- The go row binds the deciding files from the runner commit onward (`go_row_present`), not back to the identity's
  commit.
- So an edit to `survey_screen.py`, `survey_reading.py` or `stop_columns.py` after the identity run and before the go
  row would leave a stale verdict.

**What already limits it:** S-I1 and S-I2 are re-checked live on every design the survey runs, refusing as a defect,
so the exposure is S-I3 (designs dropped on real bars) and the stop-column check.

**Remedy:** cite E-104's positional token rule, which applies to every runner. Each heavy identity is held only by
`identity_tokens.held` over a cover built by `identity_cover`'s rule (BASE, the script, its import closure, and the
reading call's by-path loads). This is a clarification under an existing ruling, so it is minor. If the lead reads
E-104 as not reaching the survey's identities, the same text becomes a declared addition.

### m-3. The by-path test checks scripts in general, but data files only by name

**Where:** `tests/test_f13_draft.py:1334`.

**What it does and does not catch:**
- The test finds every `"scripts" / "<name>.py"` load in a listed module and checks that script's closure. That covers
  `scripts/h4_rebaseline.py` and `scripts/wave42_apply.py`.
- A data file read by path is checked only for the one file it names, `results/h2_overnight_flags.csv`.
- Today every such read is covered elsewhere:
  - `config/calendar_early_closes.csv` is on the line;
  - `results/search_calendar.csv` and `results/h4_registered_constants.csv` are bound by the runner part's data
    sha256;
  - `vendor/stage2/results/stop_band.csv` is bound by the gate part's data and the vendor manifest;
  - the bars' `manifest.json` is bound by `vendor/DATA_MANIFEST_stage2.sha256`;
  - the vendored calendars are on the line.
- A future by-path data read would not be caught.

**Remedy:** a generic scan of listed modules for `root / "results"` and `root / "config"` reads, each required to be on
the line or in a part's `data`, with a positive control.

### m-4. The screen size's specific choice has no decision row of its own

**Where:** draft line 753: "at the lead's choice inside it (Q-234's brief under E-329 (6) ...)".

E-326 (3) fixes the band: 16 to 32 seed indices, a start stride of 5 to 10. E-329 (6) says only "the coarse screen in
the band". The choice of 16 indices at stride 8 is cited to a brief, not to a row. It was made before any survey
reading, from compute only, and the pin freezes it, so no selection risk follows.

**Remedy:** let the pin row's citation name the choice, for example "screen 16 indices, stride 8, E-326 (3)'s band,
the lead's".

### m-5. Head item 5 says "done", but the reading call does not yet report the stress arms

**Where:**
- Draft lines 118-119: item 5, "status: done (E-324)".
- `extended/survey_screen.py:67-68`: "Q-234's reading call does not yet report them (the finalists' stress reading is
  a later item)".

The arms' code is built (`survey_runner.ARMS`). The search-year stress reading on the finalists, which section 15
reports beside and which decides nothing, is owed. The held-out stress floor is F-HT's.

**Remedy:** mark item 5 "done for the arms; the finalists' search-year stress reading owed with the reading call's
next item".

## Point by point: what I checked

### (1) B-1 closed, and no false pass through the unsteppable or inert classes

**How a lever is classed** (`plateau.lever_reads`):
- A lever with a generated neighbour but no live read is unsteppable for the candidate. Its reason is `ALL_REFUSED` if
  no neighbour was read, and `ALL_INERT` if every neighbour read was inert.
- Every other active lever counts its live reads.

**The three refusals, in `_check`'s order:**
1. Unreadable: no steppable lever holds `min_per_lever`.
2. Too few: fewer than `min_neighbours` (4) live reads, or any steppable lever below `min_per_lever`.
3. A spike: the share holding is below `min_share` (1).

So a candidate whose every lever is unsteppable is refused; it is never carried. A carried candidate has at least 4
live reads, every one holding.

**Gate refusals still refuse the candidate.** A neighbour refused by the book or the gate is not a space refusal. It
raises `_Refused` out of `plateau.check`, and `choose_finalists` refuses the candidate. The saving that gates a
neighbour's table first stands in earlier neighbours, but a verdict returned after a stand-in raises `SurveyRefused`.
No refused-by-gate lever can become "unsteppable".

**Inert cannot hide a difference.** `same_journey` compares every key of the design arm, start by seed, exactly. The
composite and the limits are functions of that arm and the shared sessions left, so an inert neighbour's reading
equals the candidate's.

**The test space matches the spec.** `tests/test_plateau_classes.py` uses `test_survey_parts.SLOTS` and `SOURCES` and
`survey_parts.HELD` and `DESIGN_WIDE`. I checked each against the survey-spec block's `space.params`, and they are
identical. The test covers:
- each class accepted on a perfect plateau;
- an all-inert candidate refused as unreadable;
- the old counting restored as a mutant, which rejects every class.

**My own synthetic check** (in the scratchpad; seconds; no bars). On the declared space and rule, for each of the six
classes plus the wholly inert one, I planted a spike on one live lever: 3 per-seed sds worse, sd 1. All eight were
refused as spikes, with each class's named lever reported unsteppable beside. One structural fact it showed: `london.0.T1`
(one source) is `NO_STEP` everywhere, and in a single-component design the off slot's `.on` is space-refused. Both are
expected.

**Sections 9 and 16 updated.** Section 9 now requires the power gate to run `plateau.check` as built, with single-
component and RL3 plants. Section 16 carries the fix round.

**Tests run:**

| file | result |
|---|---|
| `tests/test_plateau_classes.py` | 17 passed |
| `tests/test_plateau.py` | 30 passed |

### (2) The screen size

**No screen reading reaches the ranking:**
- `survey._keep` keeps screen readings apart (`screen_readings`, `screen_selection`, `screen_limit_readings`).
- `promote` ranks only screen readings and re-reads the promoted cells at the deciding size.
- `finalist_candidates` ranks only `ctx.readings`, which hold deciding-size readings only.
- Rounds 5 to 8 propose from deciding readings. The proposer's `SS.admit` on the promoted ledger would refuse a
  screen-protocol reading.
- `memo_key` carries the seeds and starts, so a screen reading never stands for a deciding one.
- `limits_inside` reads the selection value beside only.
- `test_survey.py` holds this with mutants of each size code point (`test_q234_a_mutant_of_each_size_code_point_is_killed`).

**The indices collide with nothing:**
- They are `survey_seeds.screen_range(16)`: the coin role's next 16 above the re-read range, so they are disjoint from
  the deciding and re-read ranges.
- `check_spec_seeds` and `check_screen_size` enforce this at `load_spec` for the Topstep runner, and refuse an omitted
  screen.
- The only other user of `screen_range` is `identity/screen_identity.py`. It draws under the identity role's own seed
  in part SV-I, so its keys differ in the seed word.
- The coin key carries the start and the seed index, so two ranges never share a draw.
- The block is checked disjoint from H3's and H4's at import. F-HT's proposed coin seed is a different seed.
- Inside the identity role, one seed serves the Sobol scramble (a spawn-key child stream, `search_space.child_rng`) and
  the coin keys (nine words, part 17). These cannot collapse to one stream.

**The MDE statement is right.**
- The screen reads n = 16 indices x N/8 starts = 2N units; the deciding size reads 16 x N = 16N.
- MDE scales as 1/sqrt(n), so the ratio is sqrt(16N / 2N) = sqrt(8), as line 788 says, up to whole-start rounding.
- The independence across starts that the formula assumes holds for coin noise, because the coin key includes the
  start.
- No stale "four times", "80 to 83" or "every 4th start" remains (`tests/test_f13_draft.py:548` refuses them).

**The choice of size was made before any reading** (see m-4 for the citation).

**Tests run:**

| file | result |
|---|---|
| `tests/test_survey_seeds.py` | 8 passed |
| `tests/test_survey_screen.py` | 22 passed |

### (3) The deciding-files line covers what the reading call loads

**Static imports:** `survey_reading`'s module-level and lazy imports are all on the line:
- survey_runner, survey_screen, survey_seeds, survey, wave42_r2, survey_parts, components, h4_audit, survey_route,
  survey_replay, search_space, day_calendar, design_trades, search_cut, three_way_firm.

**By-path loads:**
- `scripts/h4_rebaseline.py` is on the line, with its `extended` imports (h4_collect, journey_readings, procmem,
  user_readings, results, user_beside, three_way_s1 and the rest).
- It loads no further script by path.
- `h4_audit` loads `scripts/wave42_apply.py`, which is on the line.

**Data read by path:** each file is on the line or bound by a part's sha256 or a vendor manifest (the list is in m-3).

**Tests run:** `tests/test_f13_draft.py`, 51 passed. This includes the closure test and the by-path test with its
positive controls.

### (4) No read of 2024 or later, and no NQ from 2026-07-17, on the search path

**`load_world`:**
- It reads bars only inside `search_cut.cut(last=2023-12-29)` after `authorise`, and `check_calendar` binds the
  calendar to that last day.
- It builds the baselines through `build_bundle(last_day=...)`, each inside its own cut.
- The bars' manifest is read outside the cut. It is metadata, and `load_sources` keeps only search-year days, rolls,
  early ends and bounds.
- `read_flags` refuses a flags file with any row outside the search years.
- The FOMC and BLS calendars are filtered to the search years.

**Other inputs:**
- The stop band comes from contract arithmetic (its manifest's inputs are `rules.yaml`, `fills.yaml` and
  `instruments.yaml`, no bars).
- `stop_columns.py` refuses any row dated outside the search years.
- Both identity scripts cut at 2023-12-29.

**The survey's own guards:** the protocol has one block ending 2023-12-29 at horizon 0, `_check_output` runs
`_held_out_first` first, and `table_report` refuses a held-out tag or blocks other than the protocol's.

## What I tried that found nothing

- **A spike hidden behind an unsteppable lever:** refused in all eight classes. Only a spike lying wholly along a
  forbidden direction goes unseen (m-1), and it is not a false pass of the verdict.
- **A gate-refused neighbour misclassed as `ALL_REFUSED`:** impossible. Gate refusals raise and refuse the candidate.
- **A stand-in reaching a verdict through the new counting:** impossible. The stand-ins are marked not inert, and a
  returned verdict after one raises.
- **The box neighbourhood:** a lever that no draw moved still reads zero and is thin. F-13 declares `axes` anyway.
- **A screen reading in the rounds 5 to 8 surrogate or the candidates:** none (point 2).
- **Seed collisions:**
  - the screen against the deciding, re-read and identity ranges;
  - the identity role's scramble against its coin keys;
  - the block against H3's and H4's;
  - keys of different lengths: the coin kind's length is fixed.
  - none collides.
- **A held-out read through the flags, calendars, bars manifest, stop band, H4's bundle or the identity scripts:**
  none (point 4).
- **Stale text from the old screen:** none.

## What I could not check

- **Item 9, the power gate** (H3-D's): owed. Whether it really runs `plateau.check` on the declared space with
  single-component and RL3 plants can only be checked when it exists.
- **How often a lever is inert on real journeys** (E-325 (4)): owed with the reading call. It is the experiment already
  specified in the earlier read: about 90 screen-size readings, heavy, one clean run under the lock.
- **The real-bar identities** (`identity/screen_identity.py`, `identity/stop_column_check.py`) and B-I1 to B-I3: built,
  not run. They are heavy and the lead's.
- **Item 10 (the m-8 experiment, Q-198), BEA's calendar and the W42-R2 values:** still placeholders.
- **The rest of the merged reading call:** I did not re-read its internals (the base job's seed use, the baselines'
  stop sources, the stand-in record). That code has its own red-team read, `docs/reviews/Q223_Q234_BUILD_REDTEAM_2026-12-01.md`.

# Red team -- Q-297 combined survey draft, final full re-read (cycle 3), 2026-12-12

**Target:** `prereg/DRAFT_F-XX_combined_survey.md` on `wt/wt-features` at `1d30db0` (LF sha256
`4b1b18bfb27fd2b8630df224817e4b539cdc1d955689d28e3de88b6e8c95ab4d`, verified), and its guard
`tests/test_combined_survey_draft.py` at the same commit. Commits read: 12f06c5 (fix round 2), e6d42ae (the master
merge), 1d30db0 (the Q-297a cost fill). I read the whole text, not only the diffs. The brief said this is the last
cycle and that a BLOCK goes to the operator. I set that aside: findings were labelled on the five material classes
only, with no regard to the round count.

## Verdict: **PASS** (stands with readings)

None of the five material classes is open:
- held-out or confirmation leakage;
- look-ahead;
- math, EV or false-pass errors;
- engine or rule identity drift;
- seed collisions or vendored tampering.

Every finding of my re-read (R-1, n-1 to n-8) and E-412 (2) is answered as E-412 rules it.

The Q-297a fill follows the declared rule:
- every figure is the guard's arithmetic on the two CSVs;
- the staged fallback's state comes from the arithmetic.

The six findings below are all **minor**. No finding changes a declared rule that bears on a result. f-1 and f-2 are
wording that the fill made stale. f-3 to f-6 are statements to add beside existing rules. Per E-207 (2), each is
checked by its diff only.

## 1. The re-read's findings, answered

| id | E-412's ruling | where in text 3 | judged |
|---|---|---|---|
| R-1 (blocking) | (1) the power gate leaves the survey as a separate gate declaration of this family, pinned before the held-out test's declaration | Section 9 says the survey declares no calibration and no power gate. It sets seven obligations: (1) the whole pass line; (2) two-history worlds from distinct keys, the shared-block share printed; (3) the pass line's J seeds on a stream disjoint from every search-stage coin; (4) D1/D2/D3 on their own keys; (5) E-015 at its rate, the zero plant at most the level; (6) a fresh block, no re-run; (7) an E-333 price. Section 14 step 8 runs it before the held-out declaration's pin, and there is no held-out read without its pass. The departures list carries it. | **answered**. The defect R-1 named (selection and pass line on one history and one coin stream) is now a binding obligation on the gate. Nothing of this file's own decides on a gate it does not declare. The residual is f-6. |
| n-1 | (1) the gate's price leaves with it | Obligation 7. Section 6 says the power gate is not in S or I. | answered |
| n-2 | (3) paid-state dollars from a walk of the registered table | Section 3's S4 row reads the leaf live at the account's own paid state via the vendored `RiskPolicy`. It takes dollars only, R from S2; a leaf that trades none means no trade. Section 16 dates the author's reading of "its leaf". | answered. It reads the account's state as of the alert, so there is no look-ahead. |
| n-3 | (4) post-window fill only on a bar trading the level, or at the open when beyond it | Section 4's news rule, l.593-601 | answered. It is a standard trade-through and gap fill on the 1-minute bar after the window, and there is no fill at a level the bar never traded. |
| n-4 | (5) re-judged | `extended/h3d_rules.py` is off the deciding-files line; no gate code joins it; the pre-gate reading's runner joins it | answered |
| n-5 | (5) | Head item 3 tests S4's states against the vendored `RiskPolicy` | answered |
| n-6 | (5) | Section 6, l.736-740: the check covers the best of the registered four; a loss of power for the elected half, never a false pass; P-14e's and P-16e's limits are printed | answered. I confirm the argument: a pass still requires beating each baseline of its set inside every limit. |
| n-7 | (1) | `SEED-5` is reserved and drawn by nothing (section 12); the gate takes a fresh block | answered |
| n-8 | (5) | rewrapped | answered |
| E-412 (2) | the as-traded real path on one lane after a bit-identity test | Head item 19; section 6's h_m = (1 + 1/m)/2 on every real-path row; section 10 (b); the h_m = 1 fallback if item 19 fails | answered. The residual is f-3. |

## 2. The Q-297a fill, checked

- **Source file.** `results/q297_pilot_cost_r2.csv`'s raw sha256 equals the text's and the guard's `FILL_RAW_SHA`.
- **The pilot run.**
  - Its manifest names `6c4c7d4` as the commit and 272 units per cell (16 seeds x 17 starts, start stride 64).
  - Its cells are `control`, `a3one`, `dll`, `a17`, `rl3`, `ny_p14`, `five` and `control_end`, with no per-phase cell. That matches E-411's account of r1's failure.
  - The seed is F-13's pilot role, outside this family's block.
  - The run wrote cost rows only.
- **Ratios recomputed by hand from the CSV, and again through the guard's `_filled_rates()`:**
  - control 0.3043 / 0.4685;
  - `five` 1.3016 / 1.4100;
  - `dll` 1.1276 / 1.1227;
  - `a17` 1.1096 / 1.1521;
  - `rl3` against `ny_p14` 0.5795 / 0.5655;
  - the costliest measured cell is `five` in both arms;
  - stand-in 1.5 x `five` = 0.5942 / 0.9910.
  - All match the text to the printed precision.
- **The rule as declared** (l.880-886) against the guard's `_cost(filled=True)` (guard l.446-470):
  - The 12 `flat` cells are r10's screen rate x `five` x (`dll` if elected) x (`a17` if setting 2).
  - The 36 non-`flat` cells take the stand-in.
  - Every later row takes the largest rate among the cells it can read. That is the max of the stand-in and the costliest flat cell at r10's deciding rate; the stand-in wins in both arms.
  - The `rl3` probes take `rl3`'s ratio.
  - P-14e and P-16e take `dll`'s design-arm ratio.
  - `a3one` is applied to no cell. Its ratio is below 1 (about 0.58 / 0.50), so leaving it out is a bound, as the text says.
  - t, W and the heavy checks are r10's.
  - This is the declared rule, literally.
- **The totals,** recomputed by calling the guard's `_cost(filled=True)` from a scratch script:
  - S 94.38, T(1) 94.73, T(2) 47.63, I(2) 8.20, chain 55.84;
  - F1 saves 12.18 (T(2) 41.54, chain 49.75), so both lines are still crossed;
  - F2 saves a further 15.48 (T(2) 33.80, chain 42.01), so both lines are met.
  - "F1 and F2 both in force" is therefore the arithmetic's state.
  - The guard formats the sentence from the files (`_fill_text`) and requires the text to contain it exactly.
  - `test_the_fill_check_finds_a_planted_figure` shows the check fails on a planted S and on a planted state.
- **Nothing chosen after a look.** The stand-in margin (1.5), the costliest-measured-cell rule, the staged order F1 then F2, the 40-hour and 48-hour lines and the "applied to Q-297a's" clause are all in text 2's declared rule (b0853fe). The fill moved no rule.
- **The guard** (42 tests) passed at `1d30db0` (`python -m pytest -q tests/test_combined_survey_draft.py`, exit 0).

## 3. Findings

All are **minor**: none is in the five material classes, and none moves a number that decides.

**f-1 (minor) -- two sentences the fill made stale.** Section 16's row at l.1347 reads "neither F1 nor F2 in
force; the `as_traded` reading on one lane ... the recomputed cost arithmetic from r10's cost rows only". Section 10
(b) at l.1098-1100 reads "unless section 6's F1 comes into force, which at r10's rates it does not".
- **Why it matters:** both are true of r10's rates. But the filled sentence (l.873) puts F1 and F2 in force, so the pinned text would state two plans. A reader of section 10 (b) or 16 alone would expect the real path at the screen and the probes on the re-read's 64 indices.
- **The failure it allows:** no number moves, because the rule is applied by arithmetic. The risk is a builder wiring the screen's real path and the re-read probes from section 10 (b)'s wording.
- **Remedy:** at the pin's commit, the section 16 row reads "F1 and F2 in force at Q-297a's filled rates, by the arithmetic (E-333)". Section 10 (b)'s parenthesis names Q-297a's filled rates, under which F1 is in force and the real path starts at the deciding size.

**f-2 (minor) -- the probe rule's text does not say F2 moves it.**
- **What the text says:** section 6's probe paragraph (l.774-781) pairs the probes "on the finalist's own re-read (indices 16 to 79, every 5th start)". Section 13's count and section 11's `rl3` prints say the same. F2, now in force, moves the probes to indices 0 to 15 (l.902-906). That cost is stated there: "the probes are read on the seeds the candidates were ranked on."
- **What is not stated:**
  - Under F2, an adopted variant's conditions (ii) to (iv) are read on the selection seeds. The variant takes the reference's coin keys and so shares part of its winner's curse.
  - The fixed sequence's order for a finalist carrying an adopted variant is read off the reference's re-read, since the variant has no re-read at 16 to 79.
- **Why it is not material:**
  - The adoption difference itself (i) is biased against adoption, which is conservative.
  - The held-out test decides on disjoint coin seeds and unread years at its own level, so the search-year bias cannot raise the held-out false-pass rate.
  - The order is never a cut.
- **Remedy:** one sentence in the probe paragraph covering four points:
  - under F2 the probes read indices 0 to 15;
  - the variant's (ii) to (iv) are printed with section 6's m-10 winner's-curse label;
  - the finalist's keep and its place in the order stay the reference's re-read readings;
  - "a probe never reorders the finalists" already implies the last point, so it only needs saying.

**f-3 (minor) -- a failed item 19 at the filled rates cannot be cured by F1 and F2.** I called the guard's own
`_cost(broadcast=False, filled=True)`, the h_m = 1 case the text prescribes if item 19 fails:
- S 130.42, T(2) 65.65, chain 73.86;
- after F1, 54.19 / 62.39;
- after F1 and F2, **T(2) 42.94 and the chain 51.15, both over their lines**.

The text's rule then says the text is re-declared before its pin (l.908-910). This is consistent: item 19 runs before
the pin (section 14 step 2). But the text does not say that item 19 is now a feasibility condition of this
declaration as written.
- **The failure it allows:** none at the level. Item 19's outcome could, however, force a re-declaration that nobody planned for.
- **Remedy:** a sentence beside the filled figures: at Q-297a's rates, a failed item 19 leaves both lines crossed after F1 and F2, so the text is re-declared under the rule already written. The figures are to be computed by the guard, not typed.

**f-4 (minor) -- the per-phase stand-in's margin over the costliest flat cell is thin.**
- **What the rule does:** it takes 1.5 x the costliest *single-lever* measured cell (`five`), at Q-297a's raw rate. The composed flat cell with `five`, `dll` and `a17`, at r10's screen rate, already costs 0.548 / 0.956 seconds a unit against the stand-in's 0.594 / 0.991.
- **The consequence:** the stand-in sits only about 8 % (design) and 4 % (real) above its own flat sibling. The 36 per-phase cells, half of them elected and half on setting 2, are therefore costed at almost no per-phase premium. Section 6 calls the stand-in "conservative", but that rests mostly on the re-check.
- **Why it is not material:** this is the declared rule, applied literally. The re-check before the screen measures one per-phase cell and recomputes every row with the staged rule, refusing (l.891-894).
- **The headroom:** T(2) 33.80 against 40 is about 6.2 hours of T(2), or roughly 12 serial hours at w = 2.
- **Remedy:** state the thin margin beside the stand-in, so that the re-check is read as the real bound and a per-phase premium above roughly 15 % is expected to move the plan.

**f-5 (minor) -- which control timing is "the pilot's own control cell".**
- **What the pilot did:** it timed the control twice, `control` first and `control_end` last (82.78 and 79.32 s design; 127.44 and 126.16 s real, per 272 units). The fill divides by the first.
- **The effect:** the mean would raise the 12 flat cells' ratios by about 2 % (design) and 0.5 % (real). It changes no row taken at the stand-in, and the state (F1 and F2 in force; 33.80 / 42.01 against 40 / 48) is unchanged.
- **Status:** the rule names "the extended pilot's own control cell (the r10 design re-timed in the same run)", which reads naturally as the first. It is not a look-driven choice, since the first was the declared control before the run.
- **Remedy:** name `control` (not `control_end`) in the rule's sentence. `control_end`'s drift (about 4 % design, 1 % real) can be printed beside as the timing noise.

**f-6 (minor; a note for the gate declaration's red team, not for this file) -- what the moved-out gate can still choose with the finalists in view.**
- **What the obligations fix:** obligations 1 to 7 fix the world (two histories, distinct keys), the coin streams, the sub-runs' disjointness, E-015's condition at its rate, the seeds, the record and the price.
- **What they leave to a declaration drafted after the finalists' row (section 14 step 8):**
  - the number of worlds a class;
  - the history construction (block length and source pool);
  - the plants' form at delta\*;
  - the reduced-form pipeline's form.
- **Why it is not material here:** the held-out level (2.2 (a) at 0.05 / (k (k + 1))) does not depend on any of them. What a post-finalist choice could move is the gate's pass or fail, the printed history-level false-pass rate and the stated power.
- **Remedy (for that declaration):** it fixes those four by rule, independent of the finalists' identities, or states each as chosen with the finalists known (E-207 (2)). Its red team checks that.
- **A related process point under E-326:** the prerequisite chain to the held-out read is now this survey (chain 42.01 hours under F1 and F2) plus the gate, which is unpriced. A gate above about 6 hours puts the chain over 48, and E-326's operator brief is due at the gate's pricing, not later.

## 4. What I tried that found nothing

- **Leakage.**
  - No line of text 3 reads a session from 2024-01-02 on.
  - The real path's block ends 2023-12-29 with the horizon embargo at that end.
  - Section 14 states that nothing of this search reads the held-out years, and that the search carries no `Judged-block reads:` line.
  - The read ledger's new line (the F-15 run 1 failed-run line) ends 2021-12-31.
  - The Q-297a manifest reads cost only, on the search years.
  - `SEED-4` is drawn by nothing here and is disjoint from every search-year seed.
  - The gate is pinned before the held-out declaration, and section 13's k is assigned at the held-out row.
- **Look-ahead.**
  - n-3's post-window fill uses only the bar being filled.
  - S4's paid leaf reads the account's state at the decision.
  - The probes and the stress arms read no bar after their alert beyond what the vendored engine already reads.
  - The `as_traded` one-lane broadcast draws no coin, so broadcasting it across seed indices reads nothing extra, and it is conditional on a bit-identity test.
- **The zero-edge convention.** It is adopted word for word from the template (section 5). The fix round did not touch it.
- **Seeds.**
  - Section 12's roles are unchanged except `SEED-5`, now reserved.
  - Indices 0-15 serve two roles, the deciding size and the pre-gate baseline reading. The text says they are keyed identically on purpose; it is a refusing equality check, not two uses.
  - F2's use of 0-15 for the probes is the probes' cells under their own part ids, paired as declared.
  - The Q-297a pilot's seed is F-13's registered pilot role, outside the block.
  - I wrote no block literal into this note.
- **The count.** It is 48 + 6 = 54. With F-15's 124 and F-14's 372 carried, the total is 550. Neither F1 nor F2 adds a design.
- **E-015.** The pre-gate reading refuses before the go row, and the survey's own check must equal it.
- **The best-day rule (0.55).** The engine use is unchanged from text 2, which I checked against `lockstep.py` and `rules.yaml` in cycle 2.
- **Identity drift.** No change touches the engine or `vendor/`; the merge e6d42ae brought only master's records.
- **The guard.** It passes. Its planted-figure test fails on a planted S and on a planted state, so the fill check can fail.

## 5. What I could not check

- Item 19's bit-identity result, the per-phase cell's measured cost and the gate declaration do not exist yet.
- I did not run the pilot. I recomputed its arithmetic from the committed CSV.
- I did not re-run the house seed search across every worktree and ref. I relied on the guard's tracked-file scan, which passed.

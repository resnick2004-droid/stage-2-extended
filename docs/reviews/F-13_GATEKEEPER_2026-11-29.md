# Gatekeeper read: `prereg/DRAFT_F-13_topstep_survey.md` (wt/wt-fs1 cf0de24), 2026-11-29

> machine check: `scripts/decl_lint.py` (`--pin --as prereg/F-13_topstep_survey.md`) -- exit 1, 10 errors, 5 warnings;
> read by hand against prereg/TEMPLATE_design_search.md

**Verdict: REFUSED. Nothing is renamed and no F-number is assigned.** Four blocking items, all of them the pin's
preconditions. The draft names each one as unmet itself: its head, lines 17-115, and section 14 step 2, lines
1034-1039. The substance passes: every red-team finding of the three reads, the form read and E-308 (a) to (d) is
answered. The next read is the gatekeeper's, on the filled text, after the red team has checked the diff of the filled
values (the draft's own step 14.1).

## What was run

- The file is wt/wt-fs1 at `cf0de243c585fbb4a2e952c4c9a0df402b38babd`. The worktree is clean before and after this
  read. Its LF sha256 is `c3412ffb7f55c5a5e811debdf48371ba41ebb1b58c7e62985cd77ffe8cab78ee`, which equals the caller's.
- `tests/test_declarations_fixed.py` (main tree): 9 passed. No pinned declaration has been edited.
- `tests/test_design_search_template.py` (main tree): 64 passed.
- `tests/test_f13_draft.py`, the draft's own test, run in the worktree with no cache and no bytecode: 43 passed.
- The lint's errors:
  - Error 1, the `F-XX` placeholder, is the gatekeeper's to replace and is not a defect.
  - Errors 2-10 are the placeholders `<...>` at lines 754-759, 763, 764 and 821 (items 1 and 2 below).
- The lint's warnings are files that do not exist yet: `results/w42_r2_values.csv`,
  `prereg/H3_three_way_deciding.md` and `extended/survey_parts.py`. The other two concern `results/s1_range.csv`, which
  is absent from the worktree only (it is present in the main tree).

## Blocking

1. **Section 7: the inputs are not written (lines 753-759, 763, 764). Template 7, CHARTER 3.9.**
   - Lines 753-759: the seven limits' values, the bankroll budgets and B\*, the caps lo and hi, the weights, the form
     (composite or fallback) and delta\*.
   - Line 763: the no-harm margin's value.
   - Line 764: the do-nothing floor's value.
   - Every one is "<...> (awaiting W42-R2's application, Q-189)". `results/w42_r2_values.csv` does not exist.
   - The rule is "every input ... written in the file before its pin ... A value 'to be set' after the pin is refused."
   - **Smallest change:** apply W42-R2 once (Q-189) and cite its output's sha256 in the lead's row. Copy each value
     from the output key the draft names beside it (lines 26-35). The red team then checks that diff.
2. **Section 9: the H3-D placeholder (line 821). Template 9.**
   - Missing: the plants' grid, the synthetic generator and its fitted parameters' source, and the replicate counts.
   - Cited only as "H3-D's, by its declaration <...>". `prereg/H3_three_way_deciding.md` does not exist and has no
     pinning row.
   - The rule is "their inputs ... fixed in the file before the pin."
   - **Smallest change:** declare and pin H3-D. Then cite its LF sha256, its row and its replicate counts at line 821.
3. **The survey-spec block and the build (lines 704-739; head items 2-11, lines 39-114). Template 6 and 1, U-1.**
   - Every hash in the runner's one input is `<...>`: the protocol's sha256, the objective's `values_row` and
     `code_sha256`, `no_harm.margin` and `margin_row`, the plateau's `steps` and `tolerance_se`, each part's `data`,
     `sha256` and `digest`, and the engine's sha.
   - As written the block is not a spec the runner accepts (`SpecRefused`), which the draft intends.
   - The build items are not built: `extended/survey_parts.py`, the playbook writer, the stress arms, the BEA calendar,
     the seed block in `three_way_seeds.py`, the bound's refusing test, the m-8 experiment and the power gate's pipeline.
     So the deciding-files line (line 183) cannot be re-checked against the built closure.
   - **Smallest change:** build, review and merge items 2-11. Fill the block's hashes from the build. Re-run
     `tests/test_f13_draft.py`'s closure check against line 183.
4. **No scout's challenger brief (Q-150).**
   - None is on record for F-13 under `docs/reviews/` or `docs/plans/`, and no row records why it was skipped. The
     draft's own step 14.1 (line 1030) requires one.
   - **Smallest change:** run the scout's challenger brief on the filled text, and answer each finding in the draft.

## Minor (for the lead's pin row, not the author)

- **m-1. W42-R2's added floor `net_month_12_p50` was set after the lead and the operator saw P-14's H4-B search-year
  figures beside the early look.**
  - Item 7 and E-221 require the limits to come from "a rule declared before H4 is read".
  - The draft discloses this (lines 753 and 1167, and section 11) and claims no more than that. E-296 and E-299 (2)
    record the same.
  - The pin row should state the lead's acceptance in terms: the value comes from the formula only, and nothing was
    chosen from the figures. It should cite E-299 (2), so that an auditor does not read the row as
    "declared before H4".
- **m-2. The F-number at approval.** By this role's rule it is the highest `F-nn` plus one. On disk that is F-03, and
  `DECISIONS.md` names `prereg/F-11_resting_levels.md`, so the rule gives **F-12** unless a row assigns F-13. The lead
  should rule on this before the pin. The reviews and the test already call the file F-13.

## Confirmed (no finding)

- **The three reads and the form read are all answered.**
  - v2's table answers every first-round and form-read finding.
  - v3's table answers v2's B-1, B-2 and m-1 to m-13.
- **V3-B1 is answered per E-308:**
  - (a) contracts by `modes_rules.size` at the account's state, with C-1's end: lines 57-63.
  - (b) `survey_route.STAND_ASIDE` and T(d) per session: lines 52-57.
  - (c) the test against the taken-trade log, three account states and a mutant writer: lines 64-68.
- **E-308 (d), the minors, are answered:**
  - n-1, the five calendar files: line 505.
  - n-2, the firm-wide chain: line 456.
  - n-3, the reachability check (4096 Sobol points, the unit-test seed role, 32 points end to end): lines 70-77.
  - n-4, neighbours equal in expectation: line 863.
  - n-5, the gate-refused neighbour, in section 7's plateau row and in section 9.
- **No k is assigned.** Lines 10-11 and section 13 give F-HT's k at its held-out row, k = 13 next, level 0.05 / 182.
- **No `Judged-block reads:` line** and no `heldout_*` purpose. `results/read_ledger.jsonl` holds no `heldout_*` read.
- **Nothing reads NQ from 2026-07-17 or any held-out year.** The confirmation window is declared in the form in force
  (lines 362-368 and 1139-1145).
- **Seeds by role** (section 12; each named here by its role in `extended/survey_seeds.py`, its value
  only in the declaration and that module):
  - the tests' seed (`survey_topstep_tests`): the build's unit tests and the reachability check.
  - the sample's seed (`survey_topstep_sample`): `SEED-0`.
  - the coin seed (`survey_topstep_coins`): `SEED-1`, the coin role, at indices 0-15, 16-79 and 80-83, disjoint.
  - the fit's seed (`survey_topstep_fit`): `SEED-2`.
  - the plateau's seed (`survey_topstep_plateau`): `SEED-3`.
  - the held-out proposal's seed (`survey_topstep_heldout`): `SEED-4`, proposed for F-HT, drawn by nothing here.
  - H3's deciding roles: `SEED-5`.
  - the four spare seeds (`survey_topstep_spare_6` to `_9`): spare.
  - The search for reuse is on record (the v3 read repeated it: no hit).
- **The count** is 512 + 8 x 32 = 768 designs; with the twins and the plateau, at most 768 + 4 + 300 = 1072 cells. The
  early look is counted beside it.
- **Template 1's three lines are in form:** market NQ; Topstep, combine50k; the deciding files with
  `extended/reader.py` on the line. E-258's row exists with the title in force.
- **Membership:** no NQ design search has a hash row yet. Topstep has none.
- **The confirmation count on NQ** is reported, not refused. NQ's held-back window was spent by Stage 2's P-05, P-06
  and P-10, against D-107's three a market (`vendor/stage2/prereg/REGISTRY.md`). NQ from 2026-07-17 becomes a
  confirmation window only by the operator's decision (Stage 2 D-107, operator item 6), and it is a purchase.

*Edit record (E-325 (2), (3) m-2): on wt/wt-fs1 at `fb654d6` the "Seeds by role" block's seed literals were replaced by their role names, with no other change to this note at that commit; this line is the only later addition.*

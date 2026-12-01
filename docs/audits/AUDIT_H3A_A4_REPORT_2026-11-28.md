# Audit: H3-A's A4 report (`results/h3a_a4_rates.csv`, `results/h3a_a4_mdl.csv`), 2026-11-28

Auditor: an independent agent. Nothing was fixed or rerun: no CSV, manifest or declaration was edited, the engine was
not run, and no bar was read. The re-derivation scripts are in the session scratchpad (`audit_a4.py`, `audit_a4_b.py`).
They use only `csv`, `json`, `hashlib`, `math` and `statistics`, and import nothing from `extended/`, `scripts/` or
`vendor/`. I read the producing code (`scripts/h3a_run.py` at 26e1a55: `a4_history`, `build_a4_report`;
`extended/three_way_stats.py` and `extended/family_stats.py` at 26e1a55) only to learn what each column means. I
called none of it.

**Verdict: PASS WITH NOTES.** No blocking finding. Every pooled count, rate and MDL in both files agrees with my
re-derivation from the per-history inputs. Every input matches the supply record and its own manifest, and every input
was written clean at the one commit. Nothing in either file is presented as deciding.

## 1. What was audited

| item | value (from the file named) |
|---|---|
| files | `results/h3a_a4_rates.csv` (426 rows) and `results/h3a_a4_mdl.csv` (60 rows), each with its `.manifest.json` |
| manifest sha256 | rates `61d1752a...1eb11848`, mdl `7e789b14...b76e90`; both match the CSV bytes I hashed (`audit_a4.py` section 1) |
| commit, cleanliness | `git_commit` 26e1a55f601c7931a41344602028ec84f5628015, `git_dirty` false, `provenance.clean_run` = `h3a-rep4`, marker `S2X_CLEAN_RUN`; the checkout `%LOCALAPPDATA%\stage2-extended-runs\h3a-rep4` is at HEAD 26e1a55, and its `results/` copies of both outputs and both manifests are byte-equal to the main tree's |
| script, prereg, labels | `scripts/h3a_run.py`, `prereg_id` H3, `exploratory` false, `seed` null (the report draws no randomness), `variant_count` null; timestamp 2026-11-28T15:54:58+00:00 |
| parameters | `histories` 0 to 9; `inputs_commit` 26e1a55; preconditions `h3_sha256` 98c5bb94..., template v3 `876be096...` |
| declaration | `prereg/H3_three_way.md`, pinned in E-279 at LF sha256 `98c5bb94a4f3d0a921c47e683999db0577c65c78c360003ef25072238f5bc2fc`. The tree's file with CR stripped hashes to that value, and so does `git show 26e1a55:prereg/H3_three_way.md`. `tests/test_declarations_fixed.py` passes (9 tests). |
| rulings read | E-279 (the pin and the counts), E-285 (A4's split into histories 0-4 and 5-9 at M = 10000), E-290 (2) (H3-A's seeds stand), E-295 (a) (A4 read at J'), E-302 (the slots run, A2 refused), E-303 (the supply and its record) |
| inputs | 44 files supplied to `h3a-rep4`, recorded in `h3a-rep4.supply.json`: per history `h3a_a4_{1,2}_hNNN.csv` and `_p1.csv` for histories 0 to 9, the two slot premise tables, and every manifest |
| the identity it rests on | Section 16 item 2 of the declaration: the journey's race step at no cost equals the vendored `adapter.BinaryDraw`'s, held by the build's test. Also E-279's 4-path P-14 / P-16 identity on the merge result. The runner's identity on the search years is H3-D's, not H3-A's. I did not re-run either (heavy). The build files at 26e1a55 are byte-identical to build commit 4c07026 (`git diff --stat 4c07026 26e1a55` on the nine `three_way_*` modules: empty). |

## 2. Headline numbers: reported against re-derived

The comparisons in rows 1 to 4 cover all 426 rate cells and all 60 MDL rows, cell by cell.

| headline number | value as reported (file, column) | my independent re-derivation | agrees? |
|---|---|---|---|
| cell set | 426 rate rows: P1 30, P2 54, P3 72, P4 270; 60 MDL rows: P1 6, P4 54 | the declared product of section 8 built from Appendix C's grids gives 426 cells. Every one of the 10 histories holds exactly these 426 cells, once each, and the report's cell set equals the declared set | yes |
| pooled passes and draws, 426 cells | `passes`, `draws` | the sum over histories 0 to 9 of the per-history `passes` and `draws`: 0 mismatches. Draws are 50 a history for P1 and P4 (500 pooled) and 100 a history for P2 and P3 (1000 pooled) | yes |
| pooled pass rate, 426 cells | `pass_rate` | passes / draws: 0 mismatches (tolerance 1e-12) | yes |
| `true_delta_mean_beside` | mean of the per-history `true_delta` | largest absolute difference 5.6e-17 | yes |
| P1 per-history passes (300 counts) | per-history `passes` | recomputed from the stored per-draw lower limits (`_p1.csv`, `lower0`): count of draws with lower0 + delta > 0. 300 of 300 agree | yes |
| P4 per-history passes on `p_b`, 2.2(a) and EB (900 counts) | per-history `passes` | the same rule at the row's own size (`true_delta` = d mean(1 + a rho_t)): 900 of 900 agree. Each history's sum of rho_t over the 120 starts is one integer, the same for every a and d (values 60, 6, 104, 28, -88, 2, -36, 120, 70, 120 for histories 0 to 9) | yes |
| P4 at a = 0 against P1 | -- | on `p_b`, 2.2(a) and EB, the pooled counts are equal cell for cell, as they must be (the same null draws at the same size) | yes |
| the 2.2(a) bound's form | `lower0`, 2.2(a) rows | the per-draw estimate recovered as lower0 + sqrt(2 ln(1/alpha) / (J \|E_63\|)), with J = 100 and \|E_63\| = 120, agrees across the three levels to 1.0e-17. This confirms section 9's fallback formula and J \|E_63\| = 12000 (margins 0.0223, 0.0277, 0.0339) | yes |
| the EB bound's form | `lower0`, EB rows | Maurer-Pontil on (D + 1)/2 mapped back: mean - sqrt(2 V ln(2/alpha)/J) - 14 ln(2/alpha)/(3 (J - 1)), with the mean taken from the 2.2(a) estimate of the same draw. The variance V implied at the three levels agrees to a relative 6.7e-14, and no root is negative | yes |
| P1 grid MDLs (6) | `mdl_grid`: 2.2(a) 0.04 at all three levels; EB inf at all three | the smallest SIZE_GRID size whose pooled rate is at least pi* = 0.8. 2.2(a) at 0.05: rates 0, 0, 0, 0.056, 1.0, giving 0.04. At 0.01 and 0.001: 0, 0, 0, 0, 1.0, giving 0.04. EB: 0 at every size, giving inf | yes |
| P1 continuous MDLs (6, beside) | `mdl_continuous_beside`: 0.023511, 0.028871, 0.035097 (2.2(a)); 0.178894, 0.255506, 0.36498 (EB) | the 0.8 quantile of need = -lower0 over the 500 pooled draws, by numpy's linear rule: equal to 1e-12. The infimum by the order statistic is equal on 2.2(a) and lower by about 1e-6 on EB at 0.01 and 0.001 (finding N-5) | yes |
| P4 grid MDLs (54) | `mdl_grid`: 15 at 0.04, 39 inf | the same first-size rule on the pooled rates of each (a, composite, bound, level): 0 mismatches. For P4 the grid is the base size d, and the continuous column is blank as declared | yes |
| A4's premises | 40 rows; 20 deciding (the centring and variance check), all `ok` | from the premise files, every deciding row is ok, with largest \|z\| 2.10 (slot 1) and 1.15 (slot 2), under CENTRING_Z = 4. The pooled null estimate over the 500 2.2(a) draws has mean 3.83e-06, sd 0.00147, z 0.06 | yes |

Re-derived and printed beside (not headline): P2's pooled rate is 0 on every bound and level. P3 passes only at
eps = 0.02, at 0.119 (`p_b`) and 0.662 (toy composite) on 2.2(a) at 0.05. EB's largest pooled rate over all 147 EB cells
is 0. The betting bound's largest is 0.38, on P4 at a = 1 and d = 0.04, at level 0.05.

## 3. Findings, most serious first

**None blocking.** Every finding below is **minor** or a note (E-207 (2)).

- **N-1 (minor, provenance limit).** 3060 of the 4260 per-history counts (all of P2, all of P3, and P4 on the toy
  composite or the betting bound) cannot be reconstructed from any stored file. No per-draw replicate or lower limit
  is kept for them. I checked those cells only for their pooling (exact), for being monotone in the size and in the
  level (no violation in any cell), and for matching the declared cell set. Their per-history values rest on the
  producing code alone. These cells hold 39 of the 54 P4 MDLs and every P2/P3 rate. The 1200 per-history counts that
  can be reconstructed (P1, and P4 on `p_b` with 2.2(a)/EB) all agree. For a power check that decides nothing, this
  is a limit to state, not a defect. Evidence: the columns of `h3a_a4_*_hNNN.csv` and `_p1.csv`.
- **N-2 (minor, labelling).** Each per-history input manifest's description and its `parameters.histories` list the
  slot's five histories (e.g. `h3a_a4_1_h000.csv.manifest.json`: "histories [0, 1, 2, 3, 4]"), while the CSV holds
  one history (column `history` = 0). The cause is in `_write_block`: `**self.meta` overrides the block's own
  `histories`. The content is unambiguous; only the manifest label is wrong.
- **N-3 (minor, provenance).** The seed is recorded by role, not by number. Every input manifest has `seed: null`
  and `seed_roles: [h3a_histories, h3a_coins]`, with `part` A4 and `key_kinds` history/coin/plant. The numbers
  follow only through `extended/three_way_seeds.py` at 26e1a55: the roles' two seeds at part index 6. These match
  section 15's rows for A4 (histories and P4's regime signs from the `h3a_histories` seed; coin fields and the
  disjoint sets by seed index from the `h3a_coins` seed). [The lead replaced the two seed literals by their roles,
  2026-11-28: the seed block may appear only in its declared uses, `tests/test_three_way_design.py`.] The seed indices are recorded: M = 10000, DISJOINT [0, 5000) and [5000, 10000), j = 100.
  Starts and horizon are not in the manifests. My margin check confirms J \|E_63\| = 12000, i.e. 120 starts at J = 100.
- **N-4 (minor, provenance).** The supply record that ties the result to its inputs (E-303: "the inputs are traced
  by the record beside the log") lives only in `%LOCALAPPDATA%\stage2-extended-runs\`, outside version control, as
  do the 44 inputs. The result manifests carry `inputs_commit` but no input hash. The run log `h3a-rep4.log` records
  the host, the supply re-check ("44 file(s) unchanged") and `EXIT 0`, but not the command line or any summary. The
  command `--part report_a4` is attested only by the manifests' `script` and `description`. If the checkouts or the
  record are removed, the result can no longer be re-derived. Keep or cite them wherever this result is used.
- **N-5 (note, beside only).** The convention of the P1 continuous MDL is not declared. `mdl_continuous_beside` is
  numpy's linear 0.8 quantile of the needs. The definitional infimum (the smallest lift at which at least 0.8 of
  draws pass) is the order statistic, about 1e-6 lower on EB at 0.01 and 0.001 and equal on 2.2(a). The column is
  beside, decides nothing, and never changes a grid MDL.
- **N-6 (note, a choice made after the pin and before the run, labelled).** A4's seeds a draw (J = J' = 100) are not
  fixed by the declaration for A4. Section 7 assigns J to H3-D and gives J' to "H3-A's size tests". The value comes
  from E-295 (a), a ruling dated before A4 ran, which the runner calls "a reading of l.143". Every row of both files
  prints it in `j_beside`. Not "exploratory, not labelled": no A4 outcome existed when it was fixed, and it is
  labelled. But it governs what A4 can show. At J = 100, EB's constant term 14 ln(2/alpha)/(3 x 99) alone is 0.1739,
  0.2498 and 0.3583 at the three levels. That is above the grid's largest size, 0.04, so the EB lines cannot pass any
  grid size by construction, and they show 0 in every cell. The EB and betting lines therefore say nothing about
  these bounds' power at H3-D's J.
- **N-7 (note, the result against the stated expectation; not a defect).** Section 1 (P) expected that "each line
  detects its plant at the larger sizes of the grid". On the files, this holds for the 2.2(a) lines of P1 and P4,
  except the toy composite at 0.001, whose MDLs are inf. It does not hold for EB (0 everywhere), for the betting
  bound (inf on every MDL line), for P2 (0 everywhere; true deltas 0.00036 to 0.00353, below the 2.2(a) continuous
  MDL), or for P3 below eps = 0.02. The declaration makes A4 "reported, never stopping anything", so this stops
  nothing. It should still be quoted as it stands, never as "A4 passed".
- **N-8 (note, Monte Carlo resolution).** Two grid MDLs rest on a pooled rate of exactly 400 / 500 = pi*: P4 a = 1,
  d = 0.04, `p_b`, 2.2(a) at 0.001, and the same on the toy composite at 0.01. One draw fewer would make either
  inf. At 500 draws the standard error of a rate near 0.8 is about 0.018.
- **N-9 (note, how to read P4).** In H3-A there is no time condition, so P4 is P1 at the history's own size
  d mean(1 + a rho_t), as `reading_beside` says. Its pooled rate at a base size d mixes histories whose realised
  sizes run from d (1 - 0.733 a) (history 4) to d (1 + a) (histories 7 and 9). The P4 MDL is in units of d, not of
  a realised size. The betting bound's 0.38 at a = 1 comes from the histories with large positive mean rho.
- **N-10 (note).** Section 11 says the copy-against-stagger check is not run until the template defines overlap, and
  that A4 "says so". Every input manifest says so (`copy_against_stagger`); the two report manifests do not.

**Checked and holding (no finding):**
- **The declaration followed.** Sizes are SIZE_GRID, P2_LEVERS (3), P3_EPS (4), P4_A (3) and P4_SWITCH as in
  Appendix C and at 26e1a55. The composites are `p_b` and `toy_composite`. P1 uses 2.2(a) and EB only (betting and
  the clipped composite refused, m-12). P4 and P2/P3 use all three bounds and three levels. Section 8's counts hold:
  426 and 60. Ten histories (R = 10, Appendix A) are split 0-4 and 5-9 at M = 10000 as E-285 declares. There are 8
  arms (base, 3 P2, 4 P3), matching Appendix A's `arms=8`. The P2/P3 pool of 10000 seeds meets "at least a hundred
  times J" at J = 100, with equality.
- **Which rows decide.** Neither result file has a decision column, a pass/fail or a verdict. The headers are
  `..._beside` and descriptive, and both descriptions say "pass rates" and "MDLs". The only `decides = True` rows are
  in the input premise tables: section 11's kill premise, which held. **Nothing in either file is presented as
  deciding.** A4 is outside the laxity stop, which reads only A1's 36 and A2's 18 pooled counts and has not yet been
  read (A2 refused, E-302).
- **Supply and cleanliness.** All 44 supplied files hash at their source and in the `h3a-rep4` checkout to the
  record's sha256, and each record names 26e1a55. All 22 input CSVs match their manifests' sha256 and row counts. Each
  has `git_commit` 26e1a55, `git_dirty` false and marker `S2X_CLEAN_RUN` (names `h3a-a4-1` / `h3a-a4-2`, both
  checkouts at HEAD 26e1a55, `exploratory` false). All 22 were written between 2026-11-28T10:05:25Z and 11:57:06Z:
  after the commit (2026-11-27T20:39:15Z) and before the report (15:54:58Z). Both slot logs end `EXIT 0`.
- **Post-hoc choices.** I found no parameter, window, filter, subset or measure in the files that the declaration or
  a prior decision row does not contain. Choices the declaration left open (J for A4; the continuous MDL's quantile
  rule) are covered by N-5 and N-6.

## 4. Held-out reads, for the ledger

**None.** H3-A reads no bar (declaration section 4). The A4 inputs and outputs hold no date or session column, only
synthetic S1 history indices. `results/read_ledger.jsonl` has no line mentioning H3. No held-out session, no
confirmation-window session and nothing under `vendor/stage2/data` was read by this audit. There is nothing to enter
in the held-out read ledger.

## 5. Failure protocol

No check failed, so the protocol was not invoked. The two cells at exactly pi* (N-8) are not a failure; they are
recorded as a resolution caveat.

## 6. What I could not verify, and why

- The per-history counts of P2, P3 and P4 on the toy composite or the betting bound (N-1): no stored per-draw data.
- The betting bound's numbers in any cell: its replicates are not stored, so only pooling and monotonicity were
  checked.
- The disjoint pool's variance tolerance (within 0.5 of twice the single arm's): the premise rows record `ok` and
  `abs_z` but not the variances.
- That the slots read no bar. I took this from the declaration and from `a4_history`'s code path (`S1.generate`, a
  synthetic generator), not from a trace of every import.
- The identities the runner rests on (the vendored-draw equality test and E-279's P-14/P-16 identity). I did not
  re-run them: they are heavy or outside an audit's light budget.
- That the slots ran under `run.lock`: E-302 says so, and no file of the run records the lock.

## 7. Assumptions carried (state them wherever this result is used)

- The composites are placeholders (`P_B` at BUDGET = 1000 and the clipped toy composite). The rules are toy rules,
  no firm's. The histories are stylised S1.
- The report is read at J = J' = 100 (E-295 (a)), not at H3-D's J.
- There are no time legs, so the "conjoint" MDL is a single leg's.
- The copy-against-stagger check is not run.
- 0 % denial and the deciding (martingale-outcome) reading are the runner's, as declared. These are not re-derivable
  from these files.

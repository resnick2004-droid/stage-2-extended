# Audit: H3-A's stop report, A1 + A2 (`results/h3a_summary.csv`, `results/h3a_summary_per_history.csv`), 2026-11-29

Auditor: an independent agent. I fixed nothing and reran nothing. I edited no CSV, manifest or declaration, did not
run the engine, and read no bar, nothing under `vendor/stage2/data/` and no NQ from 2026-07-17. The re-derivation
scripts are in the session scratchpad (`audit_stop/audit_stop.py`, `audit_stop/audit_stop_b.py`). They use only `csv`,
`json`, `hashlib`, `math`, `os`, `datetime` and `collections`, run under `python -I`, and import nothing from
`extended/`, `scripts/` or `vendor/`. I read the producing code at d00152b (`scripts/h3a_run.py`:
`build_final_report`, `a1_history`, `a2_history`, `main`; `extended/h3a_report.py`: `evaluate_laxity_stop`,
`stop_on_pooled`, `score_pooled_cell`, `one_sided_cp_lower`, `eb_range_term`; `extended/three_way_stats.py`:
`size_label`; `scripts/h3a_a2_diag.py`: `rows_sha256`, `read_refs`) only to learn what each column means. I called none
of it. The one test I ran is the pin test (`tests/test_declarations_fixed.py`).

**Verdict: PASS WITH NOTES.** There is no blocking finding.

- Every summary row (54 pooled and 1080 per-history) agrees with my re-derivation from the per-history inputs. This
  includes the stop's verdict and its lax count.
- All 88 supplied files equal the supply record and their own manifests, and every input was written clean at d00152b.
- Every A2 per-history file equals its `DIAG` reference.
- The stop follows the declaration as pinned, and nothing is presented as deciding beyond the declared stop.

Ten notes follow. N-1 needs attention before this result is quoted.

## 1. What was audited

| item | value (from the file named) |
|---|---|
| files | `h3a_summary.csv` (54 rows) and `h3a_summary_per_history.csv` (1080 rows), each with its `.manifest.json`, in `%LOCALAPPDATA%\stage2-extended-runs\h3a-rep-r3\results\`. Neither is in the main tree's `results/` yet (held, E-290, E-309). |
| manifest sha256 | summary `a4beba4b...7ccab`, per-history `8b381b24...7515c`. Both match the CSV bytes I hashed, and the row counts and column lists match. |
| commit, cleanliness | `git_commit` d00152b057356a480e293eed55d69ee80538f259 (on `master`), `git_dirty` false, `provenance.clean_run` = `h3a-rep-r3`, marker `S2X_CLEAN_RUN`. The checkout is at HEAD d00152b. Its `git status` shows only the 88 supplied files and the 4 outputs as untracked. The supply's exclude file names exactly the 88 supplied paths, plus the user's own `**/.claude/settings.local.json`. |
| script, prereg, labels | `scripts/h3a_run.py`, `prereg_id` H3, `exploratory` false, `seed` null (the report draws nothing), `variant_count` null. Timestamp 2026-11-29T07:32:13+00:00. Description: "H3-A laxity stop (54 pooled counts, one-sided 0.05/54, E-279)". |
| parameters | `verdict` PASS_NO_LAXITY, `lax_count` 0, `stop_h3d` false, `pooled_total` 54, `per_history_count` 1080, `family_stop_alpha` 0.05, `stop_alpha_per_count` 0.05/54. `declared_pooled_n` is A1/antithetic 2000, A1/disjoint 1000, A2/exact_centred 2000. `inputs_commit` d00152b. Preconditions: `h3_sha256` 98c5bb94..., template `876be096...`. |
| run log | `h3a-rep-r3.log`: host, "H3-A verdict: PASS_NO_LAXITY (lax_count=0/54)", "supply re-checked after the command: 88 file(s) unchanged", `EXIT 0`. |
| declaration | `prereg/H3_three_way.md`, pinned in E-279 at LF sha256 `98c5bb94a4f3d0a921c47e683999db0577c65c78c360003ef25072238f5bc2fc`. The main tree's file with CR stripped, `git show d00152b:prereg/H3_three_way.md` and the `h3a-rep-r3` checkout's copy all hash to that value. `tests/test_declarations_fixed.py` passes (9 tests). Template v3 at d00152b hashes to `876be096...`, pinned in E-284. |
| rulings read | E-279 (the pin and the counts), E-290 (2) (seeds stand; smaller-J deferred), E-295 (a) to (e), E-302 to E-307, E-309 |
| inputs | 88 files supplied, recorded in `h3a-rep-r3.supply.json` (`checkout_commit` d00152b). They are `h3a_a1.csv`, `h3a_a1_premises.csv`, `h3a_a1_h000..h019.csv`, the same 22 files for A2, and every manifest. Sources: `h3a-a1-r3\results\` and `h3a-a2-r3\results\`, both checkouts at HEAD d00152b. Their `git status` shows only their own 44 outputs. |
| the identity it rests on | Section 16 item 2 of the declaration (the journey's race step at no cost equals the vendored `adapter.BinaryDraw`'s, held by the build's test) and E-279's 4-path P-14 / P-16 identity on the merge result. I did not re-run either, because both are heavy. The nine build files are byte-identical between 4c07026 and d00152b (`git diff --stat` empty). `extended/h3a_report.py`, the stop's code, is unchanged between 26e1a55, the reviewed build of E-295, and d00152b (`git diff` empty). |

## 2. Headline numbers: reported against re-derived

All figures come from the files named; "mine" means `audit_stop.py` or `audit_stop_b.py`.

| headline number | value as reported (file, column) | my independent re-derivation | agrees? |
|---|---|---|---|
| cell set | `h3a_summary.csv`: 54 keys (part, null_class, composite, bound, level); `_per_history`: 1080 | I built the declared product of section 8 from Appendix C: A1 is 2 x 2 x 3 x 3 = 36 and A2 is 1 x 2 x 3 x 3 = 18. Both files hold exactly these keys, once each, and the per-history files hold every cell under each of histories 0 to 19 | yes |
| per-history n | `n` in `h3a_a{1,2}_hNNN.csv` | floor(seeds a side / J'), from Appendix C (SEEDS 10000, DISJOINT halves of 5000, J_PRIME 100): 100, 50 and 100. 0 of 1080 differ | yes |
| pooled `rejections`, `n` (54) | `h3a_summary.csv` | the sum over the 20 per-history files: 0 mismatches. Every pooled n equals R x floor(seeds a side / J') = 2000, 1000 and 2000 (R = 20, Appendix A). The slots' own pooled files (`h3a_a1.csv`, `h3a_a2.csv`) equal the summary row for row, in every column | yes |
| `rate` | `rate` | rejections / n: 0 mismatches | yes |
| `stop_alpha` | 0.000925925925925926 in every row | 0.05 / 54 | yes |
| `stop_cp_one_sided_lo` | `stop_cp_one_sided_lo` | my exact one-sided Clopper-Pearson lower bound at confidence 1 - 0.05/54, by bisection on the binomial tail (log-gamma pmf): largest absolute difference 0 | yes |
| `stop_lax`, `lax_count`, verdict | `stop_lax` False in all 54 rows; manifest `lax_count` 0, `verdict` PASS_NO_LAXITY, `stop_h3d` false | laxity when lower bound > level: my count is 0 of 54, so my verdict is PASS_NO_LAXITY. The pooled rejections over the 54 cells sum to 0 (`rejections`) | yes |
| E-052 label beside (54 + 1080) | `beside_e052_cp_lo`, `_cp_hi`, `_label` | my two-sided 95 % Clopper-Pearson interval and "lax if lo > level": largest absolute difference 0, 0 label mismatches in either file, 0 rows labelled lax | yes |
| `beside_eb_range_term_at_j_prime` | on `eb` rows only | 14 ln(2/alpha) / (3 (J' - 1)) at J' = 100: largest absolute difference 0. Blank on every non-EB row | yes |
| per-history summary (1080) | `h3a_summary_per_history.csv` | equal to the input rows column by column (`rejections`, `n`, `rate`, the three beside columns, `decides`), with `decides` False in every row | yes |
| premises (the report's precondition) | `h3a_a1_premises.csv` (340 rows), `h3a_a2_premises.csv` (120 rows) | A1 has 180 deciding rows (9 per history, all 20 histories) and A2 has 80 (4 per history), all `ok`. The largest deciding \|z\| is 3.732 (A1) and 2.761 (A2), under CENTRING_Z = 4. Each table equals the premise records in its 20 per-history manifests, key for key and in ok/decides | yes, see N-1 |
| A2's `rows_sha256` references (E-305 (4) (a), E-309) | -- | from the `DIAG` history lines of `h3a-a2-diag.log` (histories 0-5), `-diag2.log` (8, 12) and `-diag3.log` (6, 7, 9-11, 13-19): one hash per history, no history with two, 20 of 20 covered. For each A2 history, the supplied file, its source in `h3a-a2-r3`, its manifest `sha256` and the reference are all equal: 20 of 20. `-diag4.log`'s history 10 equals its reference too | yes |

## 3. Findings, most serious first

**None blocking.** Every finding below is **minor** or a note (E-207 (2)).

- **N-1 (minor: the outcome rests on a reading made before the run; quote it beside the stop).** Every A1 premise
  statistic above 3 is in one pool: history 10's antithetic pool. In `h3a_a1_premises.csv` (`abs_z`), the deciding
  checks there read 3.732 (P_B per-seed centring), 3.341 (P_B symmetry), 3.322 (toy per-seed centring) and 3.710 (toy
  per-set centring). P_B's per-set centring in that pool reads **4.055, above CENTRING_Z = 4**, but it is
  `centring_beside` with `decides` False. That follows E-295 (e): "A1's per-set centring decides for the clipped
  composite only, P_B's printed beside."
  - **Why the ruling is admissible.** The reasoning in `docs/reviews/BUILD_H3A_REPORT_c2_2026-11-27.md` (e) is that
    for P_B the sets partition the seeds and the clip never binds. The set-level check therefore tests the same mean
    as the per-seed check, with a noisier standard error. The deciding per-seed check of that mean reads 3.732 and
    holds. Section 11 names no pool.
  - **Timing.** The ruling was made before any A1 outcome existed. E-295 sits in commit 26e1a55 at
    2026-11-27T10:39:15-10:00, and the first A1 output (`h3a-a1\results\h3a_a1_h000.csv.manifest.json`) is stamped
    2026-11-28T08:17:52Z. So this is not "exploratory, not labelled".
  - **What it means.** Under the other reading of "a pool not centred", A1 would have stopped at a premise kill.
  - **How unusual it is (my arithmetic, not a result).** A two-sided normal p of 3.732 is 1.9e-4. A union over A1's
    80 per-seed centring checks gives about 0.015. The checks inside history 10's antithetic pool share their draws,
    so they are one event, not five. The history 10 disjoint pool reads at most 2.38, and A2 has no statistic above 3.
  - **Status.** No check failed, so the failure protocol does not apply. I diagnosed nothing further: no per-seed
    data is stored, and any rerun is heavy and the lead's to schedule. I recommend quoting this note wherever the
    stop is quoted. Before H3-D's text pins, the lead may want an outcome-neutral look at history 10's antithetic twin
    (`twin_uniforms` held there, `abs_z` 0.0).
- **N-2 (minor, provenance limit).** None of the 1080 per-history rejection counts can be reconstructed from a stored
  file, because no per-draw lower limit, replicate or centre is kept. I re-derived everything downstream of the
  counts exactly: pooling, n, rate, both Clopper-Pearson forms, labels, the stop, the verdict. The counts themselves
  rest on the producing code. All 1080 are 0 (`rejections`).
- **N-3 (note, how to read the stop).** All 54 pooled counts are 0, so the stop passes with as much room as it can.
  For scale, the smallest count that would have been a laxity is 133, 36 and 9 at n = 2000 (levels 0.05, 0.01,
  0.001), and 74, 22 and 6 at n = 1000 (my arithmetic). The stop speaks only to laxity. Zero rejections at level
  0.05 over 2000 draws says the bounds are conservative at J'. It says nothing about power, which is A4's question
  and the subject of its audit's N-6 and N-7. Quote it as "no laxity detected" (the file's label), never as "the
  size is correct".
- **N-4 (minor, the scope of "PASS").** PASS_NO_LAXITY is the stop alone. Section 14's "A pass" for H3-A also needs
  the history null's rate printed (A3) and the plants' lines (A4). Rulings before the runs deferred or removed parts
  of H3-A:
  - A3: deferred to H3-D's text (E-295 (b)).
  - The stress's 15 runs: deferred (E-295 (c)). The A1 manifest's `stress` reads "not run: deferred to H3-D's text".
  - The smaller-J report: deferred (E-290 (2)). The A1 manifest's `smaller_j_report` reads "not run in H3-A".

  A4 was reported at 26e1a55. These are labelled deviations from the pinned text, none of them part of the stop.
  "H3-A passed" is not yet a true sentence. "H3-A's laxity stop found no laxity" is.
- **N-5 (minor, labelling; carried from the A4 audit's N-2).** In all 40 per-history input manifests,
  `parameters.histories` and the description list all 20 of the slot's histories, while each CSV holds one history.
  This is unchanged at d00152b, and E-304 queued it for the runner's next build.
- **N-6 (minor, provenance; carried from the A4 audit's N-4).**
  - The result is tied to its inputs only by `h3a-rep-r3.supply.json` beside the log, outside version control. The
    report manifests carry `inputs_commit` but no input hash.
  - The A2 references exist only in the `h3a-a2-diag*.log` files, also outside version control.
  - The run log does not record the command line. `--part report` is attested only by the manifests' description.
  - Keep `h3a-rep-r3`, `h3a-a1-r3`, `h3a-a2-r3`, the supply record and the four diag logs until the outputs and inputs
    are collected.
- **N-7 (note, seeds).** By role, as section 15 declares: every input manifest has `seed` null and `seed_roles`
  `[h3a_histories, h3a_coins]`, with key kinds history and coin. The report draws nothing.
- **N-8 (note, the count).**
  - `variant_count` is null in both report manifests, and `results/variants.jsonl` holds no H3 line. Its 46 lines are
    Q-18's and Q-132's, and the checkout's copy equals the main tree's.
  - That is correct: H3 judges no design and takes no k (E-279, section 8). The variants ledger logs designs tried
    (CHARTER 3.3 (f)).
  - The declared check counts are in the manifest's parameters (`pooled_total` 54, `per_history_count` 1080,
    `declared_pooled_n`) and match section 8.
  - The program's running count is unchanged: k = 13 next (CLAUDE.md, E-279).
- **N-9 (note, the A2 reference check, independently confirmed).**
  - All 20 A2 records equal their references.
  - The references were written by programs that predate the lean one: `-diag` at 8c56750, in its "run" and "fixed"
    modes with one hash each; `-diag2` and `-diag3` at 91a9c67. The equality therefore shows that the lean exact
    program and the centres substitution reproduce the earlier program's files byte for byte on every real history.
  - It does not show that either program is correct. That rests on the build's tests and the identities.
  - The diag logs carry no outcome field. Their records are `setup`, `sizes`, `start`, `stage`, `history`, `child`
    and `ref`, with memory, size, time and hash fields only. As far as the logs show, the remedy was chosen blind to
    outcome columns.
- **N-10 (note, one commit per report).** H3-A's two reports sit on two commits: A4's at 26e1a55 and this stop at
  d00152b. E-306 (2)'s family-bound reading of c2 m-6 allows this. I confirmed that the commits between them moved no
  outcome:
  - A1 at d00152b is byte-identical to A1 at 26e1a55 (`h3a-a1\results\`): 20 of 20 per-history files, the pooled
    file and the premise table.
  - A2's histories 0 to 4 at d00152b are byte-identical to the failed 26e1a55 run's. That run's history 5 file is
    the refused history's empty file (header only).

**Checked and holding (no finding):**
- **Item 1, supply and the one-commit rule.**
  - All 88 supplied files hash identically at their source, in the `h3a-rep-r3` checkout and in the record. Each
    record entry names d00152b, and each source lies in its slot's checkout.
  - All 44 input CSVs match their manifests' sha256, row counts and column lists. Each has `git_commit` d00152b,
    `git_dirty` false, `parameters.named_commit` d00152b, marker `S2X_CLEAN_RUN`, run name `h3a-a1-r3` or
    `h3a-a2-r3`, `prereg_id` H3 and `exploratory` false.
  - The inputs were written between 2026-11-29T03:41:49Z (`h3a_a1_h001`) and 07:31:41Z (`h3a_a2_premises`), after
    the commit (2026-11-29T03:21:15Z) and before the report (07:32:13Z).
  - Both slot logs end `EXIT 0`. A1 ran first, and A2 started after A1's last write: A2's pooled timestamp minus its
    logged 6349 s.
  - Memory, from the manifests: A1 ran at 2 workers, with a largest worker peak of 286.0 MB against a cap of 1192.1
    MB. A2 ran at 1 worker, with a largest peak of 828.1 MB against a cap of 2384.2 MB (history 10: 753.0 MB).
- **Item 3, the declaration followed.**
  - The stop is section 11's: one-sided Clopper-Pearson at 1 - 0.05/54 on the 54 pooled counts only, laxity when the
    lower bound exceeds the level, with `size_label` only beside. The per-history counts stop nothing (section 8).
  - The cells and n are section 8's and Appendix A/C's.
  - The premise forms are E-295 (d) and (e), recorded in the A1 manifest's `premise_forms`.
  - No key-guard, range or run refusal row appears in either premise table.
- **Item 5, what decides.**
  - Only the declared stop decides: `stop_lax`, `lax_count`, `verdict` and `stop_h3d`.
  - Every other summary column is prefixed `beside_`.
  - Every per-history row has `decides` False, and that file's description reads "never deciding".
  - The only `decides` True rows are the premise kills in the input tables, all of which held.
- **Item 6, choices after an outcome.** I found none that moved a count.
  - Every ruling that shaped the stop (E-295 (a) to (e), E-290 (2)) predates the first A1 output.
  - The A2 remedies (E-304 to E-306) followed a memory refusal, not an outcome read.
  - The A2 remedies, and every code change between 26e1a55 and d00152b, leave the files byte-identical where earlier
    files exist: A1 all 20, A2 0 to 4, A2's 20 against their references.
  - N-1's reading is the one choice the outcome depends on, and it predates the outcome.

## 4. Held-out reads, for the ledger

**None.** H3-A reads no bar (declaration sections 4 and 13: "H3 reads no session of the held-out years in any part").
The inputs and outputs hold no date or session column, only synthetic S1 history indices. `results/read_ledger.jsonl`
has no H3 line, and the checkout's copy equals HEAD's (LF sha256 `67702a9c...`). This audit read no held-out session,
no confirmation-window session and nothing under `vendor/stage2/data`. There is nothing to enter in the held-out read
ledger.

## 5. Failure protocol

No check failed, so the protocol was not invoked. N-1 is a premise that held under its declared line. I recorded it as
a caveat on quotation and diagnosed nothing further, because no per-seed data is stored and a replication is heavy.

## 6. What I could not verify, and why

- The 1080 per-history rejection counts (N-2), and A2's exact centres: no per-draw lower limits, replicates or centres
  are stored.
- The premise statistics themselves: only `abs_z` and `ok` are stored, so I checked them against the line, not
  recomputed. The same goes for the disjoint pool's variance tolerance (no variances stored) and `twin_uniforms` (no
  uniforms stored).
- That the slots ran under `run.lock`: E-309 says so, and no file records the lock. The report part runs without the
  lock by design (`require_lock=not is_report`; the manifest's `elapsed_s` is 0.33).
- That nobody read the outcome columns of the held 26e1a55 A1 files or the failed A2 run's files before the remedies.
  The byte identities in N-10 make this immaterial to the counts, but not to who saw what.
- The identities the runner rests on (section 16 item 2, E-279's P-14/P-16): heavy, outside an audit's budget.
- That the slots read no bar: taken from the declaration and from the code path (`S1.generate`, synthetic), not from a
  trace of every import.

## 7. Assumptions carried (state them wherever this result is used)

- The composites are placeholders (`P_B` at BUDGET and the clipped toy composite). The rules are toy rules, no firm's.
  The histories are stylised S1.
- The sizes are read at J' = 100 (Appendix C), not at H3-D's J.
- P_B's per-set centring is beside (E-295 (e); N-1).
- A3, the stress and the smaller-J report are deferred to H3-D's text (N-4).
- 0 % denial and the martingale-outcome reading are the runner's, as declared. They cannot be re-derived from these
  files.

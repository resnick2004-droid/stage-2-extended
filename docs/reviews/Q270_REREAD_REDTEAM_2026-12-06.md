# Red team, full re-read (cycle 2): Q-270 fix round (the exemption writer tied to its measurement)

Target: branch wt/wt-verify at 6b951f2, read whole against master (`git diff 2d5243c...wt/wt-verify`: 0ad6213, the
merge dadec40 of master 2d5243c, and 6b951f2). Brief: `docs/briefs/Q-270_2026-12-05.md`. First review (BLOCK):
`Q270_REDTEAM_2026-12-06.md` (B-1, m-1 to m-6). Read-only. The only test edits were made in a `git clone --shared`
scratch copy, and the synthetic checks used temporary repositories. There was one pytest process at a time,
`OMP_NUM_THREADS=1`, `timeout 900`, and no run.lock.

I ignored the brief's framing ("block only on a material defect with a concrete failing case") as a hint about the
answer. I used it only as the stated E-326 bar. Each label below says why it falls on its side of that bar.

## Verdict: STANDS WITH READINGS (0 blocking, 4 minor)

**B-1 is answered.** A measurement is now tied to one commit, and the writer refuses any module whose digested files
differ from that commit by more than the marker line. I re-checked all 29 lines against their own folders: every line
holds, and the 7 voided lines are refused from the old folder. **m-1 to m-4 and m-6 are answered. m-5 is answered as
far as the writer goes.**

Two minor findings stand out and should be fixed before the merge. Neither is blocking.

- **m2-1:** the outcome files are still not bound to their manifests, so a reused folder can certify stale outcomes.
- **m2-2:** the reach refusal names 4 readers and runs only when a line is written. The package has many more readers
  in the exempt modules' undigested reach, so a later edit there leaves an exemption live.

Both have a concrete synthetic failing case. I label them minor for two reasons:

- **The harm is bounded.** Any such miss is a records-tier skip that the next code commit's full fast tier runs anyway.
  No result number depends on it.
- **m2-2 is the trade-off already declared and accepted.** Q-240 m-3 and this build's own m-5 took it on. Nothing here
  makes it worse.

The 25 exemptions themselves stand.

---

## The first review's findings, one by one

| finding | answered? | evidence |
|---|---|---|
| **B-1** stale outcome files re-certified | **yes** | See the four points below the table. |
| m-1 the clean comparison untested | yes | The new case `skipped_in_all_kinds`. Mutant A (the `base` argument dropped from `RM.changed`, M12) is now killed. |
| m-2 writer order | yes | `write_exemptions` 579-586 takes every marker off first, then computes every digest. Test `test_m2_...` covers it. |
| m-3 annotated `pytestmark` | yes | `_unmark_text` 651-678 handles `AnnAssign`. The writer refuses a marker it cannot remove (528-529) and fails when a marker survives (582-583). Parametrised cases 567-569. |
| m-4 "both mutations" wording | yes | Lines 34 and 325 say three kinds. |
| m-5 direct-only digest | as far as the writer goes | `reach` (410-423) plus `RECORD_READER_FILES` (365), refused at write time (530-532). The residue is **m2-2**. |
| m-6 master's staged work voids 5 | yes | Master 2d5243c is merged and voided 7 lines. The writer refused the old folder for them, and they were re-measured at dadec40. See B-1 point 3. |

The four points of B-1's evidence:

1. **Every manifest names its commit.** `records_measure.py apply` writes HEAD, and `stamp` writes it for the clean
   run. `exemption_problem` (472-533) refuses in four cases:
   - the four runs are at different commits;
   - a digested file is not in that commit;
   - a digested file was dirty in any run's `status_before`;
   - a digested file now differs from the commit's bytes, other than by the marker line.

   It also refuses any test collected now that the clean run did not run.
2. **The mutants are killed.** I ran 7 writer mutants in the scratch clone against the Q-270 tests (`-k "writer or b1
   or m2 or reach or cli or stamp"`, `-x`), and all 7 were killed:
   - A: the clean comparison removed;
   - B: the commit-bytes check removed;
   - C: the dirty check removed;
   - D: the reach refusal removed;
   - E: the one-commit check removed;
   - F: the collected-now check removed;
   - G: the not-in-commit check removed.

   Unmutated, these tests pass 23/23, and the whole `tests/test_records_marker.py` passes 76/76 on the clone at
   6b951f2.
3. **Every line re-checked against its folder.** I called `exemption_problem` directly (it writes nothing) with a
   collection made now:
   - The 22 lines certified from `m77de52b` return None. These are the 18 Q-270 lines and Q-240's 4.
   - The 7 lines certified from `mdadec40` return None.
   - The same 7 are refused from `m77de52b`, naming `scripts/run_clean.py`, `extended/mac_supply.py` or
     `extended/survey.py` as "changed since the measured commit".
   - `exempt_problems()` returns [] and `missing()` returns [].
4. **The test the first review asked for exists.** `test_b1_a_module_edited_after_its_measurement_is_refused_from_the_old_outcome_files`
   covers an edit that is refused whether or not it is committed. A second test covers a helper added after the
   measurement, and runs at two commits.

---

## Blocking

None.

## Minor

### m2-1 -- the outcome files are not bound to their manifests: a reused folder certifies stale outcomes

- **Where:**
  - `scripts/records_scan.py` `main` 706-727 reads `<run>.tsv` and `<run>.manifest.json` independently.
  - `exemption_problem` 497-512 checks the manifests' commit against the tree but never ties a TSV to its manifest.
  - `scripts/records_measure.py` `stamp`, `apply` and `outcomes` record nothing about the outcome file or its run.
- **Evidence (synthetic check `stale_demo.py` in my scratch folder, run on the branch's `records_scan`):**
  1. A folder holds a four-run measurement at c1.
  2. The module's existing test is edited to `write_text(open("DECISIONS.md").read())` and committed as c3.
  3. The folder is reused: `stamp` and the three kind manifests are rewritten at c3, but the TSVs are not.
  4. The writer accepts the line, and the guard reports `missing []`, `problems []`.

  Only a new test id is caught, by the collected-now check. An edit inside an existing test, or in a digested helper
  or package file, is not caught.
- **How it happens in practice:** the scratch driver `q270-wt-verify/measure7.sh` writes `"$M/$k.xml"` and converts
  it with `outcomes` whatever pytest's exit was. It prints `pytest exit $?` and does not act on it.
  - JUnit XML is written only at the end of the pytest session. If a re-measure into a reused folder is killed by the
    5400 s timeout, or refused by the fast-tier lock, the previous measurement's XML is left in place.
  - That XML is converted again under fresh manifests. This is B-1's output (new code certified on old outcomes) by a
    different input.
- **Why it is minor:**
  - It needs two procedural faults: a reused folder and an unnoticed failed run. The folder convention (`m<commit>`)
    makes reuse unlikely.
  - The harm is the bounded records-tier skip described in the verdict.
- **Remedy (small):**
  1. `outcomes` takes `--manifest` and writes the TSV's sha256 and the JUnit `testsuite` `timestamp` into it.
  2. `stamp` and `apply` record their UTC time.
  3. The writer refuses on any of these:
     - a TSV whose sha256 differs from its manifest's;
     - a run whose JUnit timestamp is earlier than its manifest's time;
     - a manifest with no sha256 for its TSV.

     The `m77de52b` folder can carry the sha256 of its already-verified TSVs, marked as added after the fact like its
     commit.

  A simpler alternative: `stamp` and `apply` refuse when the folder already holds a `.xml` or `.tsv` for that run, so
  a folder serves one measurement only. Add one test: stale TSVs beside fresh manifests are refused.

### m2-2 -- the reach refusal names 4 readers and runs only at writing; the exempt modules reach many more, undigested

- **Where:**
  - `scripts/records_scan.py` 365 (`RECORD_READER_FILES`, 4 files) and 530-532 (the refusal, in `exemption_problem`
    only).
  - `exempt_problems` 342-357 and `required` 322-339 check the digest only.
  - Docstring 44-47.
- **Evidence:**
  1. **Synthetic check (`reach_demo.py`).** An exempt `tests/test_ex.py` imports `extended/a.py`, which imports
     `extended/b.py`. The digest covers `a.py` only.
     - After the line is written, `b.py` is edited to read `ROOT / "DECISIONS.md"`: `missing []`, `problems []`.
     - `b.py` is then edited to `from extended import report`, one of the 4 named readers: `reach` now contains
       `extended/report.py`, and still `missing []`, `problems []`.

     The refusal binds only when a line is written. Nothing re-applies it later.
  2. **The real tree (`reach2.py`; AST constants with docstrings excluded, as `direct_reasons` reads them).** 56
     package files name a record, a docs/ path, a Markdown glob or a git listing in code. 11 of the 29 exempt modules
     reach some of them outside their digest. The undigested record-naming files per module:

     | exempt module | undigested record-naming files reached |
     |---|---|
     | `test_heavy_marker_guard.py` | 18 |
     | `test_mac_watch.py` | 17 |
     | `test_run_clean.py` | 14 |
     | `test_mac_supply.py` | 13 |
     | `test_run_clean_supply.py` | 13 |
     | `test_survey_parallel.py` | 12 |
     | `test_studio_export.py` | 12 |
     | `test_survey.py` | 11 |
     | `test_h3a_report.py` | 11 |
     | `test_seed_derivation_guard.py` | 6 |
     | `test_family_stats.py` | 5 |

     The list of 4 misses, among others:
     - `extended/reader.py`: DECISIONS.md, the held-out ledger and tokens. It is undigested for `test_git_scan`,
       `test_h3a_report`, `test_mac_watch`, `test_seed_derivation_guard` and `test_studio_export`.
     - `extended/identity_rows.py`: DECISIONS.md.
     - `scripts/run_lock.py`: STATUS.md and PROGRESS.md. It is undigested for `test_survey`, `test_survey_parallel`
       and `test_heavy_marker_guard`.
     - `scripts/q82_validation.py`, `scripts/q108_calibrate.py` and `scripts/q126_calibrate.py`: all four logs and
       docs/.
     - `extended/survey.py`, `extended/triggers.py` and `extended/mac_assignments.py`.

     Also, `test_heavy_marker_guard.py` 762-773 runs a child pytest collection of other test modules chosen at run
     time. Their import-time code lies outside even `reach`.
- **The failure it allows.** An ordinary code commit gives `extended/reader.py` an import-time parse of `DECISIONS.md`.
  1. The guard voids every exemption that digests `reader.py` (q173, q194*, run_clean, survey and others), and these
     are re-measured or marked.
  2. `test_mac_watch.py`, `test_studio_export.py`, `test_git_scan.py`, `test_h3a_report.py` and
     `test_seed_derivation_guard.py` stay exempt, because `reader.py` is undigested for them. They are never
     re-measured.
  3. A later records-only commit that breaks the parse skips them in the records tier.
- **Why it is minor:**
  - It is the trade-off the build declares (docstring 44-47; Q-240's accepted m-3; the first review's m-5, minor).
  - The fallback always fires: the next code commit runs the full fast tier, and so does a merge, per the merge
    checklist.
  - A records-tier break through a shared reader is usually also caught by that reader's own marked tests (all of
    `test_reader_*` that are not exempt, `test_identity_*`).
  - No research number passes through the hook.
  - The docstring's phrase "refuses a module whose whole reach holds a records reader" overstates the protection: it
    means the 4 named files, at writing only.
- **Remedy (cheap; recommended before the merge, since Q-270 multiplies the reach):**
  1. Widen the digest to the module's current direct files plus every file in `reach(p)` whose code names a record
     (`direct_reasons` non-empty). Recompute it in `digest` itself, so `required` and `exempt_problems` see it. A new
     record read anywhere in the reach then changes the digest and voids the line.
  2. Move the `RECORD_READER_FILES` refusal into `exempt_problems` too.
  3. Reword docstring 44-47 to "one of the four named readers".

  Cost: `reach` over the 29 lines took 21.4 s cold here, against 2.1 s for `exempt_problems`. Memoising
  `helper_imports` and `code_imports` per file should cut that, since most of the reach is shared. The change voids
  the exempt lines once (a re-certification from the same folders is refused, because the new digest set holds files
  that changed since 77de52b). So it needs one re-measure. Alternatively, keep the digest and record the widened set
  as a second column checked by the guard.

### m2-3 -- the hand-filled commit fields of `m77de52b`: defensible once, but the practice should be closed

- **Where:** `q270-wt-verify/m77de52b/*.manifest.json` (`commit_source`); the doc's added paragraph.
- **Checked:**
  1. Each kind manifest equals the original from the time of the run plus `commit` and `commit_source`, every other
     key equal.
  2. The originals' mtimes are 13:46, 14:26 and 15:16 -1000, and the clean run ran from 21:33:06Z to 23:46:11Z.
  3. The worktree reflog has HEAD at 77de52b from 11:31:10 to 16:19:50 -1000, and the rewrite run ended at 02:18:48Z
     (16:18:48 -1000), inside that window.
  4. The four TSVs are byte-identical to the worker's originals, which the first review matched to their XML.
  5. The writer confirms every digested file of the 22 lines equals 77de52b's.
- **Two cases that do not mislead:**
  - The clean run's `status_before ''` is asserted, not recorded. A dirty file during the clean run could only make
    the clean outcomes differ from the kinds', which refuses; it cannot pass.
  - So the fill is defensible.
- **Remaining issue:** the manifests are unauthenticated JSON, and this fill sets a precedent. Anyone can write the
  current HEAD into an old folder's manifests, which is m2-1's route done on purpose. That is no stronger a forgery
  than hand-writing the exempt line, which the guard also cannot tell apart. Still, the procedure should say so.
- **Remedy:**
  1. The doc states that a manifest is never edited after its run, and that `m77de52b` is the one recorded exception
     (its `commit_source`).
  2. The writer prints the measurement folder and commit it certified from, so the commit message records the
     provenance.
  3. m2-1's sha256 binding removes most of the room.

### m2-4 -- wording: the refusal list and the reach

Docstring 44-47 and the doc's paragraph say the writer refuses a module whose reach "holds a records reader". Say
"one of the four named readers (`RECORD_READER_FILES`), at writing only". Also say that the digest is not re-checked
against the reach afterwards, until m2-2 is done.

---

## What I tried that found nothing

1. **The whole diff of tests/.** The only edits are the 25 one-line `pytestmark = pytest.mark.records` removals, the
   exempt file, and `records_marker_measured.txt` gaining `test_mac_packages.py`. `scripts/pre-commit` is unchanged.
   The records tier is still `records and not slow and not heavy`.
2. **The dadec40 measurement.** I read `measure7.sh`, `measure7.log` and the four manifests:
   - Each manifest is at dadec40.
   - `status_before` lists only `scripts/records_measure.py`, `scripts/records_scan.py`,
     `tests/records_marker_exempt.txt` and `tests/test_records_marker.py`. None is in any of the 7 modules' digests,
     and the writer's dirty check would have refused one that was.
   - Each run has 437 tests. That equals the collected count of the 7 modules (7 + 153 + 12 + 43 + 30 + 167 + 25).
   - All passed in every run: 291 records mutated, plus 14 notes added for the decoy and row runs.
   - The run timestamps (14:50Z to 16:10Z) fall inside HEAD = dadec40 (04:49 to 06:41 -1000).
3. **Spot-check of exempt modules for real-tree record reads,** by grep and by reading every real-`ROOT` use:
   - `test_studio_export.py`: a child process with cwd ROOT that runs Stage 2's validator on tmp files. Its
     `STUDIO.rglob` is outside the repository.
   - `test_h3a_report.py`:
     - `git diff head HEAD` over `H3_BUILD_FILES` and `REPORT_FILES` is the same commit on both sides, so it is
       always equal.
     - `repo / R.H3_DECL_PATH` is a prereg file.
     - Its DECISIONS.md is `tmp_path`'s.
   - `test_mac_watch.py`: `W.ROOT` is patched to `mac_world`'s synthetic tree.
   - `test_run_clean_supply.py`: it copies named code files into a toy root, and its `rglob` runs inside the toy
     checkout.
   - `test_seed_derivation_guard.py`: it uses `rglob("*.py")` and a `git show` of a pinned `.py`.
   - `test_heavy_marker_guard.py`: line 879 `(ROOT / "DECISIONS.md").name` takes a name, not a read. Its `git archive`
     of a pinned commit takes `tests`, `identity`, `scripts` and `extended` only.

   None reads a record of this tree. `extended/mac_assignments.py`, reached by `test_mac_watch`, parses text it is
   given; the agent reads the file from `origin/master` through the patched root.
4. **The commit check's edge cases** (code reading):
   - An untracked digested file is refused as not in the commit.
   - A new `scripts/<name>.py` that shadows a bare import joins the digest set and is refused.
   - A removed import changes the module, which is refused.
   - Paths in `_status_paths` handle renames.
   - The allowance for the marker line applies only to what `_unmark_text` removes.
5. **The collected-now check.** `junit_id` maps pytest node ids to the TSV form. No module showed "collected now but
   not in the clean run" on the real folders, so the mapping holds on this tree's ids, parametrised ones included.
6. **Merge state.** Master is at 2d5243c, the branch contains it, and the only uncommitted file on master is
   `docs/briefs/Q-275_2026-12-06.md`. The first review's m-6 risk is gone.

## What I could not check

- I did not rerun either measurement (hours, serial, through the lock). I relied on the logs, the manifests and the
  TSVs, which agree with each other and with the reflog.
- I did not follow every chain in m2-2 to a function an exempt test actually calls. The table counts static reach. The
  measurement shows no outcome dependence at the measured commits.
- Dynamic reads (a path built from data, `-m package.module` in a package file's subprocess, a child pytest over a
  computed module list) are outside both `reach` and the digest. This is Q-240's declared residue.

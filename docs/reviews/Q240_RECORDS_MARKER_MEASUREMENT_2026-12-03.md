# Q-240: the `records` marker, measured (wt/wt-verify, at 6eb432b, c363d4d and e731bf8, 2026-12-03 and 2026-12-04)

The brief (`docs/briefs/Q-240_2026-12-03.md`, goal (2)): the marker set is settled by measurement, not by guess -- a
static scan for tests that read a records file, then every records file mutated (a decoy that breaks its form, and a
valid new row) with the fast tier run against each mutation, the marker covering every test that failed under any
mutation. This note records how it was done and what it named. It holds names only: the measured list itself is
`tests/records_marker_measured.txt`, the scan is `scripts/records_scan.py`, the tool `scripts/records_measure.py`.

## The records

The allow-list of the pre-commit hook's records tier (`scripts/pre-commit`, `is_record_path`): `DECISIONS.md`,
`STATUS.md`, `TASK_QUEUE.md`, `PROGRESS.md`, `config/mac_assignments.json` and every `docs/**/*.md`. Nothing else was
added (the brief allowed it only with a reason; none was found). A `.py` or a `.csv` under `docs/` is not a record.

## The procedure

On the worktree at 6eb432b, clean, with its data junctions as every worktree has them:

1. `python scripts/records_measure.py apply --kind decoy`: every tracked records file mutated at once -- a line of
   invalid UTF-8 inserted after its first line and a table row of the wrong form appended (the assignment file: an
   invalid JSON tail) -- and one decoy note added to each docs/ folder; all of it staged, as a records commit's hook
   sees it.
2. The fast tier through the machine-wide fast-tier lock, serially, with a junit report:
   `python scripts/fasttier_lock.py run -- python -m pytest -o addopts= -q -p no:cacheprovider -m "not slow and not heavy" --junitxml=<scratch> --durations=60`.
3. `restore` (refuses unless `git status` is empty afterwards), then the same with `--kind row`: a valid decision row,
   queue row, progress line, a paragraph in every other note, one more run in the assignment file, one valid new note
   in each docs/ folder.
4. `outcomes` and `changed`: every test module with a test that failed or errored under a mutation, or whose outcome
   differed between the runs, is named. A failure for another reason (a baseline failure) is told apart by the
   clean tree's own full fast tier (below, Baseline failures).

**How the files were grouped** (the lead's instruction: about six hours in all, docs/ in a few classes, not a run per
file). One run per mutation kind, every records file mutated in that run at once: the classes are the kinds (form
broken; a valid new row or note), not the files. The marker is one marker for every record, so what it must cover is
the union over files of the tests each file's mutation changes; a test that reads a record and is upset by its
mutation is upset whichever other records are mutated beside it. The one way a combined run can hide a test -- a
test that passes because two mutations cancel (it skips or loops over nothing when one file is broken, and so never
reads the other) -- is covered three ways: a skip counts as a changed outcome, the second run keeps every file
well-formed (so such a test runs whole there), and the static scan marks every module that names a record in its own
code whatever the runs show. The second run covered only the modules the first run and the scan had not already put
in the marker set: a module already marked cannot leave it, so running it again could not change the set.

## The decoy control

`tests/test_records_marker.py::test_the_decoy_control_a_test_the_scan_misses_is_caught_by_the_measurement`: a module
that reads DECISIONS.md under a computed name is invisible to the scan; the measurement's decoy turns its passing test
into a failing one and `records_measure.changed` names it. The real runs found modules of exactly this kind (below):
they are in the measured list, so the marker covers them although the scan does not see them.

## The second, targeted pass (at c363d4d)

Master moved during the build (6eb432b to c363d4d). A second pass, the same two mutations, ran on the worktree at
c363d4d with this build's own uncommitted modules in place (`apply --allow-dirty`: no staged change, no changed record,
the tree's state checked equal after `restore`), over the modules the first pass had not already put in the marker set
by its outcome: every module the scan names but the first runs left unchanged, this build's two new test modules, and
every test module added or changed on master since 6eb432b. Its only failures were the same three tests in both runs,
failing for this build's unfinished state at the time (the guard, before `--fix`; and `test_git_scan`'s refusal of a
raw `subprocess.run([... "grep" ...])` line in a planted-module string of `test_records_marker.py`, since rewritten):
no outcome differed between the runs, so the measured list gained no module.

## What it named

- **The measured list** (`tests/records_marker_measured.txt`): every module with an outcome changed by a mutation.
  All of them failed or errored under the decoy; the row run changed none outside them.
- **Named by the measurement, missed by the scan** -- the decoy control's case, found in the real suite. Each reads a
  record through package code (the reader's held-out rows and pins, the identity tokens, the declared lever spaces, a
  script in a child process): `test_cl_build.py`, `test_components.py`, `test_h3a_run.py`, `test_h4_build.py`,
  `test_h4_fixes.py`, `test_lever_space.py`, `test_lever_space_declared.py`, `test_lever_space_firms.py`,
  `test_place_records.py`, `test_plateau_classes.py`, `test_pp_run.py`, `test_preflights.py`, `test_rd01_reading.py`,
  `test_rd05_runners.py`, `test_rd05_terms.py`, `test_replay_records.py`, `test_router.py`, `test_search_space.py`,
  `test_seed_literal_boundary.py`, `test_survey_parts.py`, `test_survey_playbook.py`, `test_survey_reading.py`,
  `test_survey_replay.py`, `test_survey_route_identity.py`, `test_survey_runner.py`, `test_three_way_mutations.py`,
  `test_three_way_runner.py`, `test_triggers.py`.
- **Named by the scan, unchanged under the mutations**: marked all the same, because the first two mutations only
  insert and append, and a whole-tree guard (the seed-block greps of `test_early_look.py` and `test_breakeven_fidelity_2.py`, the
  price-level and identity-token scans) fails on what a records commit *types* -- a seed number or a price in a note
  -- which no generic mutation can stand for. The exception, `tests/records_marker_exempt.txt`: a module read by hand
  to touch records only in a temporary tree or through a non-record path (`test_records_tier.py`,
  `test_family_o_states.py`, `test_family_stats.py`, `test_run_clean.py`, `test_run_clean_supply.py`,
  `test_vol_descriptive_authorised.py`), each line bound to the digest of the module, its tests/ helpers and the
  package code they use, so an edit voids it. Re-measured under the third kind (below): unchanged.
- **Neither**: a module the scan does not name and the runs left unchanged needs no marker (most of the suite).

## Baseline failures

None: master's tree at 6eb432b passed the whole fast tier in the main tree before the first pass, so every failure
under a mutation was the mutation's. Two modules (`test_decl_lint.py`, `test_family_o_runner.py`) read DECISIONS.md at
import: under the decoy they fail to collect (the run used `--continue-on-collection-errors`), and a collection error
counts as a changed outcome of the module.

## The durations clean-up

`--durations=60` on the clean full tier: the slowest tests are end-to-end synthetic runs in child processes, already on
module-scoped fixtures; none was found slow for no reason, so none was changed. One pattern costs time only when
failing: a `functools.lru_cache` does not cache an exception, so a cached subprocess helper that raises re-runs for
every test that calls it (`test_rd01_reading.py`'s reading under the decoy) -- harmless on a passing tree.

## The third pass: the rewrite mutation (the red team's B-1, 2026-12-04)

The red team (`docs/reviews/Q240_REDTEAM_2026-12-04.md`, B-1) found a live test the two passes could not see:
`test_trace_check.py` traces every registered number of the report pages (`docs/report/**`) through package code, and
the vendored trace reads with `errors="replace"`, so a decoy line is tolerated and an appended row leaves every
existing number in place. A records commit that edits a number on such a page broke it under a records verdict.

**The method.** A third mutation kind, `rewrite` (`scripts/records_measure.py`), changes existing content and adds
nothing: every digit of every Markdown record rotated (d -> d + 1 mod 10: every number, date, id and hash moves), and
one existing row deleted (the last table row that is not a header rule; a file with no table loses its last non-empty
line); in the assignment file, every string's digits rotated and every integer plus one, the JSON kept valid. All of
it staged, as before. One fast-tier run through the fast-tier lock, on the worktree at the merge of master e731bf8
(with this fix's uncommitted code in place, `--allow-dirty`), over every test module not already carrying the marker --
the six exemptions among them, so they were re-measured under the new kind. Restored after, the tree's state checked.

**What it named.** One module: `test_trace_check.py` (the registry's numbers no longer found on the rewritten pages).
No other outcome changed; the six exempted modules passed unchanged, so their exemptions stand under all three kinds
(their digests recomputed under the wider digest, below).

**And the guard so it cannot recur silently (B-1 (4)).** The scan now also names a test that imports or names a
records reader of the package -- `extended.trace`, `extended.report`, `scripts/trace_check.py`,
`scripts/build_report.py` (`records_scan.RECORD_READERS`) -- which marks `test_trace_check.py`, `test_report.py` and
`test_journey_page.py` (the two latter read the same registry through the report builder; they passed under the
rewrite, and are marked by the scan all the same). The rewrite control (`tests/test_records_marker.py`) shows the
new kind catching a tolerant reader that the decoy and the row both miss.

**The exemption digest (m-3)** now covers the package modules each exempt test and its helpers use directly (imported,
or named by file as a script it runs), so an edit to the code an exempt test drives voids the exemption.

## What neither the scan nor the measurement can see

A test module added after this measurement that reads a record only through package code (extended/, scripts/,
identity/, a script run in a child process) not on the scan's list of records readers. Its failure on a records commit
shows at the next full fast tier. **Where that is** (corrected after the red team's B-1 (3)): every code commit runs
it; every merge commit the lead concludes runs it (the lead merges with `git merge --no-commit` and commits with
MERGE_HEAD present, which always takes the full tier); and a branch that holds any records-tier commit runs the fast
part at its merge (`python scripts/check_verdicts.py --merge-gate master..<branch>`; the merge checklist's E-274
shortcut needs a full verdict at the tip and no records commit in the range). What is not covered is a records commit
made on master itself between merges: there the next full tier is the next code commit or merge. The remedy is to
re-run this procedure when such a test is added (`scripts/records_measure.py`; light, three fast-tier runs).

The three kinds insert, append and rewrite; a dependence on a record's content that none of them disturbs (a test that
reads one particular row's wording, through package code) is the residue. The scan marks every module whose own code
names a record, scans the whole tree or drives a known records reader, which is where such a dependence is written.

## The fourth pass: Q-270's re-measure and the exemptions it allowed (wt/wt-verify, 2026-12-05 and 2026-12-06)

The brief (`docs/briefs/Q-270_2026-12-05.md`): measure what the records tier costs, then narrow it only by the guarded
route. **The timing** came from one serial junit run of the whole fast tier on the clean worktree at 77de52b (the
per-module seconds summed from it); the figures are in the hand-back and its decision row, not here. **The
re-measure**: the three kinds (decoy, row, rewrite), each applied by `scripts/records_measure.py`, staged, run serially
through the fast-tier lock and restored, over every module the scan names and the measured list does not hold (the
four standing exemptions among them), on the same clean tree; each compared with the clean run's own outcomes.

**What it named.** One module changed: `test_mac_packages.py` (it reads `docs/OPERATOR_SETUP.md`; the decoy and the
rewrite failed it). It is now in the measured list. Every other module the scan names was unchanged under all three
kinds.

**Exempted** (unchanged under all three kinds, and read by hand to touch records only in a temporary tree or through a
non-record path; the reason is each line of `tests/records_marker_exempt.txt`): the survey modules on
`tests/survey_world.py`'s synthetic roots, the Mac supply and watch modules on `tests/mac_world.py`'s synthetic world,
the clean-run modules on toy repositories, the held-out reader's Q-173 and Q-194 modules on `test_reader_heldout`'s
synthetic trees, the heavy-marker and git-scan guards, the prereg-glob modules, the price-level guard (CSV and TSV
only), the vendor and seed guards that read code or the snapshot only, the studio export and the H3a report. Each line
was written by `python scripts/records_scan.py --exempt` (Q-270), which refuses a measured module, a module some kind
or the clean run did not run, and any changed outcome, takes the marker off and computes the digest itself.

**Kept marked though unchanged**, because by hand each reads this tree's records or is named by the brief: the records
readers of the package (`test_report.py`, `test_journey_page.py`); the whole-tree seed scans (`test_early_look.py`,
`test_breakeven_fidelity_2.py`, `test_rd05_draft.py`, `test_topstep_seeds.py`, `test_p14_validation.py`,
`test_p14_validation_b.py` -- these read `config/mac_assignments.json` or `docs/`); the drafts' scratch-folder scans
(`test_pp_draft.py`, `test_rd03_draft.py`, `test_rd04_draft.py`, `test_rd_firms_draft.py`); `test_hooks.py` (the
decision-log hook counts the real log's rows); `test_git_env.py` (it runs measured modules' tests in this tree);
`test_identity_cover.py` (the identity tokens); and this guard's own `test_records_marker.py`.
`test_topstep_audit_scan.py` was unchanged at 77de52b, but code its digest covers changed on master before the commit
(`extended/topstep_audit.py`, `extended/survey_replay.py`), and its re-measure at the new master was stopped while it
waited for the lock with memory short: it stays marked until it is measured again.

**No scan rule was narrowed**: the time sits in modules named for a records file written into a temporary tree, which
no rule can tell from a real read without the measurement; an exemption, voided by any edit to its digest, is the
guarded way.

**The red team's B-1 (Q-270 fix round; the lead's red-team note Q270_REDTEAM_2026-12-06).**
The first writer checked old outcome files against the tree as it is now, so a module edited after its measurement
could be re-exempted from the old files. Now every manifest names its run's commit (`records_measure.py apply`, and
`stamp` for the clean run), and `--exempt --measurement <folder>` refuses four runs at different commits, any file the
digest covers that the commit does not hold, that was changed in the tree while a run was made, or that differs from
the commit but for the marker line, and any test collected now that the clean run did not run. The Q-240 and Q-270
manifests predate the commit field: the folder of the 77de52b measurement carries it, added after the fact from the
worktree's reflog (HEAD at 77de52b across the clean run and all three kinds, as the red team checked), each manifest
saying so. The 25 lines were rewritten through the fixed writer from that folder; their digests came out unchanged.
Master then moved (2d5243c: Q-271, Q-238b, Q-264 round 9, Q-273) and changed files the digests of seven exemptions
cover (`test_heavy_marker_guard.py`, `test_mac_supply.py`, `test_mac_watch.py`, `test_run_clean.py`,
`test_run_clean_supply.py`, `test_survey.py`, `test_survey_parallel.py`); the fixed writer refused to restore them
from the 77de52b folder. They were measured again, the clean run stamped and the three kinds applied at the merge
dadec40 (this build's own uncommitted code beside them, outside every digest, `--allow-dirty`), each run serial
through the fast-tier lock; no outcome changed, and their lines were written from that folder. The other eighteen
were re-certified from the 77de52b folder after the merge, byte for byte.

**The red team's re-read (m2-1 to m2-4; the lead's note Q270_REREAD_REDTEAM_2026-12-06).** Four minors, each closed
in the code and its test (the hand-back names the test and the mutant that each kills):

- **m2-1, an outcome file bound to its manifest.** `stamp` and `apply` record their run's start (`started`, epoch
  seconds) and refuse a folder that already holds that run's manifest, report or outcome file: a folder serves one
  measurement. `outcomes --manifest` writes the outcome file once and binds it: the manifest gains the file's sha256
  and the junit report's own start, refused when the report started before the run (an old report beside a fresh
  manifest, the red team's stale_demo) or when the manifest is already bound. The writer (`load_measurement`) refuses
  an unbound manifest, an outcome file whose sha256 is not the bound one, and a report that did not start after its
  run. This round's measuring driver (a scratch script beside its folder) acted on pytest's exit: anything but a pass
  or a test failure (an interrupted run, a timeout, a refused lock) stops the measurement before its outcome file is
  written.
- **m2-2, the reach in the guard.** The digest now also covers every file of the module's whole reach whose own code
  names or opens a record by the scan's own rules (`direct_reasons`: the four logs, `config/mac_assignments.json`, a
  docs/ path, a Markdown glob, a whole-tree listing, an import of a records reader), recomputed by `digest` itself, so
  the guard (`required`, `exempt_problems`), not only the writer, voids a line when a record read appears anywhere in
  the reach; and the guard also refuses a line whose module reaches one of the four named readers
  (`RECORD_READER_FILES`) at every run. A file of the reach that names no record stays outside the digest; it joins it
  by the very edit that makes it read one. The child pytest of `test_heavy_marker_guard.py` over a module list chosen
  at run time stays outside every static rule (the residue said above).
- **m2-3, manifests are never edited after their run.** The one recorded exception is the 77de52b measurement, whose
  commit fields were added from the worktree's reflog (each manifest's `commit_source`); it is not repeated. The
  writer prints the folder and the commit it certified from, and the commit message carries that line.
- **m2-4, the wording.** The docstrings and this note say "one of the four named readers (`RECORD_READER_FILES`)"
  where they said "a records reader", and say where each check runs (at writing, or in the guard at every run).

**The re-certification.** The widened digest voided 13 of the 29 lines (the guard named them at once). All 29 were
measured again into one fresh, bound folder -- the clean run stamped and the three kinds applied at 6b951f2, this
round's uncommitted scripts and test file beside them (`--allow-dirty`; none is in any of the 29 digests), each run
serial through the fast-tier lock, each outcome file bound to its manifest. No outcome changed under any kind, and
every line was rewritten by the writer from that folder: the sixteen lines the widened digest left standing came out
byte for byte as they were, the thirteen it voided with their new digests.

**Master merged** (31de98c: Q-275, Q-272) at 94b4f22, before the commit. It changed files five digests cover
(`extended/mac_supply.py`, `scripts/run_clean.py`, `tests/mac_world.py`, `tests/test_mac_supply.py`), and the guard
named the five at once. They were measured again into a second fresh, bound folder at 94b4f22 (the same procedure;
this note, a record, patched out during the runs). Four were unchanged under all three kinds and their lines were
rewritten from that folder (`test_heavy_marker_guard.py`, `test_mac_watch.py`, `test_run_clean.py`,
`test_run_clean_supply.py`). **`test_mac_supply.py` changed**: Q-272's new cite test reads `DECISIONS.md` for E-357
and failed under the decoy and the rewrite. Its line was dropped, it joined the measured list, and its marker is back
(the file is master's again). This is the guard doing its work: the merge voided the line, and the measurement, not
the old exemption, decided.

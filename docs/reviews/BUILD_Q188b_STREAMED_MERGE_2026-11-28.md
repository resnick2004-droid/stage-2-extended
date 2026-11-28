# Red team: Q-188b's streamed H4-B merge (wt/wt-h4fix d4328ba, parent 7ed79fb), 2026-11-28

**Target.** `git diff 7ed79fb d4328ba`: `scripts/h4_rebaseline.py` (the streamed `merge_h4_b_parts`, the reference
`_merge_h4_b_parts_in_memory`, `funded_lifetime_compact`, `summarise_baseline_readings(groups=...)`,
`project_merge_peak_mb`), `scripts/h4_merge_memory.py`, `tests/h4_merge_cases.py`, `tests/test_h4_merge_stream.py`.
Read through git at d4328ba, not the worktree's files: the worktree holds a merge of master in progress (its
`extended/procmem.py`, `extended/survey.py` and others differ from d4328ba), so every test below ran in a `git archive`
extract of d4328ba under my scratch folder, with `GIT_DIR` pointed at the main repository so the test that reads
7ed79fb's source could run `git show`.

**The brief.** It explains why the build exists (E-304 (5)) and lists six points to attack. It does not ask for a
particular conclusion. I attacked the six points and looked past them.

## Verdict: stands with readings (PASS WITH MINORS)

I found no input in reach of the real parts on which the streamed merge's three files differ from the in-memory
merge's. Every refusal of the in-memory merge is still there, with the same condition, read across all parts. The
summariser change gives identical values on every path. The findings below are about test coverage, wording, and one
failure mode that leaves files behind; none of them changes a declared rule or a number.

## Findings

No finding is blocking.

### m-1 (minor): the "numeric trades column with a word" case uses a word pandas reads as blank

- **Where:** `tests/h4_merge_cases.py:75-83` (`c_types`, `p3={"trades_kw": {... "text_in": ["exit_code"]}}`, which
  claims to cover "a numeric trades column with a word in one part"), and `scripts/h4_merge_memory.py:234` (`text_in`
  writes `"n/a"`).
- **Evidence:** `"n/a"` is one of `pd.read_csv`'s default NA tokens. A synthetic check (`a\n1\nn/a\n2\n`) reads as
  `float64`. So the case adds one more blank to a float column. It never makes the text-versus-number concatenation
  (`str` or `object` against `int64`/`float64`, giving `object`) that the docstring says it tests.
- **What it allows:** a change to `_conform`'s cast that is wrong only for a text-against-number column would pass the
  identity tests. The code is right today: my counter-examples with real words pass (see "What I tried").
- **Remedy:** use a word that is not an NA token (for example `"abc"`), and have the case assert that the part reads
  that column as `str` or `object`.

### m-2 (minor): two refusals of the streamed path are never made to fire

- **Where:** `tests/h4_merge_cases.py:179, 231-234` (`c_reread_changed` tampers a units part inside `_layout`, before
  the readings are computed). `scripts/h4_rebaseline.py:2916` (the `_StreamedTable` row-count refusal) and `:3107`
  (`_write_trades` re-reading each trades part through `_verified_read`).
- **Evidence:**
  - No case changes a trades part after the first pass, so the sha check on the trades write pass is never exercised.
  - No case makes the streamed row count differ from the counted one.
- **What it allows:** two plausible mutants survive every test:
  - `_write_trades` calls `pd.read_csv(part.trades)` directly, skipping the sha check. A trades part changed during
    the merge would then be merged unverified.
  - The count check is deleted. A mask that drops rows would then be written silently. `odd_arms` would catch that
    only through a sha mismatch, and only if the dropped rows happened to change the bytes.
- **Remedy:**
  - Add a case that tampers a trades part once the units file's manifest exists. My scratch check below does exactly
    this and is refused correctly.
  - Add a case that forces a count mismatch, for example by patching `_arm_units` to drop one row.
  - Assert the refusal class and message for both.

### m-3 (minor): a refusal during the writes leaves a partial file with no manifest in the results folder

- **Where:** `scripts/h4_rebaseline.py:2897-2916` (`_StreamedTable.to_csv`) and `:3096-3120` (`_write_units`,
  `_write_trades`). The re-read sha check and the row-count check fire inside the writer's `to_csv`. The vendored
  writer writes the manifest only after `to_csv` returns.
- **Evidence:** a scratch check (synthetic parts) tampered trades part p2 after the units manifest was written. The
  merge refused with `h4_trades_p14_p2.csv: sha256 mismatch vs manifest`. It left behind complete units and readings
  files with their manifests, plus a partial `h4_trades_p14.csv` with **no** manifest. `test_every_refusal_fires`
  asserts "a refused merge writes nothing", but only for refusals made before any write.
- **What it allows:** no wrong number can be read:
  - The partial file has no manifest, so `read_result` refuses it, and downstream binds the three files by sha256.
  - The complete units and readings come from verified parts.

  But a later merge into the same results folder refuses with `ResultExists` until someone removes the files by hand.
  The in-memory merge could fail between its three `write_result` calls too, but its window was narrower: it read
  nothing during the writes.
- **Remedy:** either (a) have `_StreamedTable.to_csv` unlink its own partial file before re-raising, or (b) state in
  the merge's docstring and the run note that a mid-write refusal leaves files that must be removed before a rerun.
  Option (a) is cleaner.

### m-4 (minor): the merge test's reference shares the edited summariser; say so

- **Where:** `tests/h4_merge_cases.py:212` runs `H4R._merge_h4_b_parts_in_memory`. Its body is 7ed79fb's unchanged
  (checked: the only differences are the name and the docstring), but it calls today's `summarise_baseline_readings`,
  which d4328ba changed.
- **Evidence:** so `test_streamed_merge_is_byte_identical` holds streamed against in-memory *with the same new
  summariser*. The summariser is held to its 7ed79fb source separately, by `summariser_refactor` (`summariser_at`:
  7ed79fb's function source from git, run in today's namespace). That check runs on one synthetic unit set:
  odd arms, blank readings and arms, horizons 21 to 252, blank funded strings. `prefix-identity`'s `memory_v0` (a
  script, not a test) covers real prefixes. Together these cover the chain, and the helpers in the shared namespace
  (`JM`, `HA`, `READING_LABELS`, `RECORD_READ`, `W42`) did not change between 7ed79fb and d4328ba.
- **What it allows:** nothing today. If one of those helpers changes later, the summariser test's "old" function will
  silently use the new helper.
- **Remedy:** say in `test_h4_merge_stream.py`'s docstring that the merge identity is conditional on
  `summariser_refactor`. Optionally load `_merge_h4_b_parts_in_memory` from 7ed79fb's source too, the way
  `summariser_at` does, so the reference is 7ed79fb end to end.

### m-5 (minor): the projection test's comment, and figures typed into code

- **Where:** `tests/test_h4_merge_stream.py:138-141`, and `scripts/h4_rebaseline.py`'s `MERGE_PEAK_*` constants.
- **Evidence:**
  - The comment says "the real P-14 and P-15 part sizes", but only P-14's byte sizes are listed.
  - Those sizes are typed in from held files.
  - The four coefficients come from the hand-back's `measure` runs, which are not result files. The comment says they
    bound every measured peak; I could not check that (see below).
  - The projection decides nothing: it is only logged, never compared with `MERGE_MEM_BUDGET_MB`.
- **What it allows:** nothing in the research. An underestimate gives an out-of-memory failure, not a wrong file.
- **Remedy:** correct the comment (P-14 only, or add P-15's). Name, beside the constants, the hand-back and the
  `measure` command line the coefficients came from.

### m-6 (minor, outside Q-188b's scope; for the queue): the auditor still reads the merged files whole

- **Where:** `scripts/h4_rebaseline.py:3261-3288`. The auditor runs `pd.read_csv(up)` on the merged units, then
  `summarise_baseline_readings(udf, ...)` over every arm at once, then `udf.iterrows()` over every unit.
- **What it allows:** the memory ceiling that motivated E-304 (5) comes back at the audit of the merged P-14 and P-15
  files: a refusal or a crash, not a wrong result. Its values are unaffected by this build: it uses the `units_df`
  path, and `funded_lifetime_compact` equals `JM.funded_lifetime` there.
- **Remedy:** a queue item. Before the audit runs on registered baselines, either size it or stream it (the same
  `_arm_groups` route, with `ov_map` built per arm).

### m-7 (minor): `h4_merge_memory.py measure` does heavy work without the lock

- **Where:** `scripts/h4_merge_memory.py:355` and `main`'s `measure` branch.
- **Evidence:** at `--scales` up to 1 it writes and merges synthetic parts at the real files' sizes, which is several
  GB and the in-memory reference up to `--memory-max-scale`. It neither takes nor checks `run.lock`. `run_h4_b`
  refuses without the lock (`require_lock=True`).
- **What it allows:** a second heavy job on the machine (CLAUDE.md, "one at a time under run.lock"). No result is
  written: everything goes to a temp folder, and the script refuses a folder under `results/`.
- **Remedy:** have `measure` check that `run.lock` is held when any scale is above a small threshold, or say in its
  docstring that it is heavy above that threshold and must run under the lock.

## What I tried that found nothing

**Byte identity.**
- **Reference body.** I diffed 7ed79fb's `merge_h4_b_parts` against d4328ba's `_merge_h4_b_parts_in_memory`: only the
  name and the docstring differ.
- **Column types.**
  - `_representative`/`_layout`/`_conform` against `pd.concat` on full parts. Under pandas 3.0.5 (the installed one,
    with pyarrow) the concatenation's type comes from the types alone. I checked synthetically:
    - `int64` against an all-blank part gives `float64`;
    - `str` against an all-blank part gives `object`;
    - `int64` against a **header-only** part gives `object`.

    Each matches, because the representative of an empty part is that empty part.
  - For pandas 2's rule (all-blank join units left out), the representative keeps each column's all-blank status, and
    so each block's. My reading of pandas 2's `JoinUnit.is_na` says the layouts agree. I could not run pandas 2 (below).
  - `pd.read_csv`'s `low_memory` chunked inference: each part is always read whole by the same call in both
    implementations, so a mixed-type `object` column is the same frame in both.
- **Counter-examples run** (synthetic parts, both merges, write chunk 3; every one byte-identical in all three files,
  manifests identical apart from the time and the free disk):
  - a real word in a units float column and in two trades columns, one of them whole-number (`str` against
    `int64`/`float64`);
  - a `bool` column in one part, `int` in another, and `float` with a blank in a third;
  - floats that print in exponent form or at full precision (`1e-7`, `1e22`, `5e-324`, `-0.0`, `+-inf`, `0.1+0.2`,
    `2.5e16`), against whole numbers above 2^53 in another part;
  - columns blank in a part's first rows and filled only in its last;
  - a header-only units part with a zero-row trades part;
  - an arm absent from one part;
  - the trades' two late columns placed in the middle of a 47-column part, beside 45-column parts;
  - one units part with its columns in reverse order;
  - text with commas, quotes and an accented character (CSV quoting, UTF-8);
  - `seed` read as float with a blank in one part;
  - an extra arm whose reading reads as a number.
- **Order.**
  - A stable sort of the concatenation by (arm, start, seed) is the same as taking arms in sorted order, each arm's
    rows in part order, then a stable sort by (start, seed). pandas' multi-key sort is a stable lexsort.
  - Blank arms go last in both, and are written by `_write_units` but skipped by `_arm_groups` (groupby drops them).
  - Groups are read in (arm, reading) order, so `deciding_medians` ("off" before "off_as_walked") is filled in the
    same order.
  - `fr.index` is set to the in-memory frame's positions, though the summariser never reads the index.
- **Formatting and line endings.**
  - pandas' CSV writer already formats in its own internal chunks of rows (`100000 // n_cols`), and floats, ints and
    text are formatted value by value. The outer chunk can only matter for datetime or timedelta columns, and the parts
    have none (no `parse_dates`). My synthetic whole-against-chunked float write matched.
  - The header is written once.
  - `open(..., newline="")` plus pandas' `os.linesep` gives the same line endings as `to_csv(path)`.
  - `_StreamedTable` gives the vendored writer everything it reads (`to_csv(path, index=False)`, `len`, `columns`),
    checked against `vendor/stage2/propedge/reporting/results.py:218-231`.

**Kept checks.**
- Present, with the same condition: missing file, sha256 against the manifest, schedules hash, kept-trades hash, disk,
  coverage, duplicates, strict overlaps.
- Coverage, duplicates and overlaps read the key columns of **every** part, concatenated and cast to the merged types,
  so no check sees only one part's slice. The tests plant defects at part boundaries.
- A part that lacks `arm` or `strict_overlaps` behaves as in the in-memory merge (blank arm last; the cast of a blank
  to int fails in both).
- The new refusals are stricter: up-front sha checks before any parse, a sha check again at every read, the row
  count, and the projection.
- The projection refuses only where the in-memory merge would also fail: no parts, or a zero-byte file, which pandas
  cannot parse.
- Pre-existing, unchanged: duplicates are checked on the deciding arm only. A duplicate in another arm makes
  `pivot` raise in the summariser.

**Summariser.**
- `funded_lifetime_compact` against `JM.funded_lifetime`:
  - the same `activation_day <= window` filter, the same `account_lifetime`, and the weight `1/len(mine)`;
  - the `int64`/`bool`/`float64` arrays hold the same values in the same order as `km_survival`'s
    `np.asarray(..., float)`, so the boolean-indexed sums are equal bit for bit;
  - no state carries across `FUNDED_DECODE_UNITS` chunks;
  - an empty arm or empty units give `[(0, 1.0)]` in both;
  - every field the summary reads is returned (`curve_payouts`, `curve_sessions`, `n_accounts`, `n_censored`);
  - the dropped `km_steps` and percentile work never raised where the summary ran.
- Moving the loop body into `_one_group` carries no stale value: `cr`, `vd`, `by_y`, `sq_info` and `sh_after` are set
  on every path before use.
- `run_h4_b` (`:2525`) and the auditor (`:3274`) use the `units_df` path, unchanged apart from (31)'s compact reading.

**Tests.** In the d4328ba extract:
- `tests/test_h4_merge_stream.py`: 33 passed.
- `tests/test_h4_fixes.py`: 24 passed.
- `tests/test_h4_build.py` and `tests/test_h4_draft.py`: 90 passed.

Mutants I checked against the tests, by reading:
- blank arms first, a header on every chunk, the duplicate, overlap, disk or schedules check removed, and the up-front
  sha check removed: each is killed (by `odd_arms`, the chunk-7 identity, the refusal tests, and the `parses == 0`
  tests);
- `_representative` reduced to the first row: killed by its unit test;
- a wrong weight in the compact reading: killed (the pool has accounts activated after the window);
- the trades re-read without its sha check, and the count check removed: these survive (m-2).

**Memory projection.** A projection that cannot be made is refused (`H4AuditRefused`, tested, before any parse). The
budget is used as a gate nowhere at run time: it is only printed. Its one use as a gate is the test at typed sizes (m-5).

**Scope.**
- Only the four files changed.
- None is on the W42 freeze lists: R1's eleven `IMPORTED_FILES` at 5e6da6e and R2's three at 5ae351d, read from the
  pinned scripts as `tests/test_w42_freeze_on_disk.py` reads them.
- Nothing under `vendor/` changed, and no result is written. The tests and the script write only to temp folders, and
  the script refuses a folder under `results/`.
- `prefix-identity` reads prefixes of search-year H4-B parts, hashes only, never values. I did not run it.
- The CLI calls the streamed merge, and the reference is called nowhere else (tested).

## What I could not check

- **pandas 2.** pandas is not pinned (`pyproject.toml` names none). Byte identity was shown only under pandas 3.0.5.
  If the merge ever runs under pandas 2, for example on a machine of `config/mac_assignments.json`, `_representative`
  must reproduce pandas 2's all-blank rule. My reading of `JoinUnit.is_na` says it does, but it is unrun. Needed check:
  the identity cases plus my counter-examples under a pandas 2.2 environment. Light: synthetic parts, about one
  minute.
- **Real data.** I read no real part's values. Identity on real prefixes (`h4_merge_memory.py prefix-identity`) and
  the measured peaks behind the `MERGE_PEAK_*` coefficients are the hand-back's claims, not checked here. Needed:
  - `prefix-identity` on P-14's and P-15's held parts, which is light (prefix copies only);
  - one streamed merge of a registered baseline under the lock, watched, with its peak compared with the projection.
    This is heavy, and it is the run Q-188b exists for.
- **Memory.** The streamed merge's actual peak at full size.

**PASS WITH MINORS: 0 blocking, 7 minor.**

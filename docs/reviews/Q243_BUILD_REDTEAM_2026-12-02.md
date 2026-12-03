# Red-team read of Q-243's build (wt/wt-mac a1c2dc9 over master eda7477) -- 2026-12-02

**Verdict: BLOCK.** One blocking finding (a licence false pass: the new pair class rules accept pairs that the
unchanged `pair` rule finds price-revealing, including Q-121's own points-over-percentage form) and five minor ones.
The recheck path's gates hold as built, except that for a failure marker written before Q-243 (p6's) the files are
bound only to manifests in the same checkout (m-1).

Read without a brief's expected answer: the diff `eda7477..a1c2dc9`, `extended/price_levels.py` in full,
`scripts/mac_agent.py` (wake, publish, recheck, guard, self-update), `extended/mac_assignments.py`,
`scripts/mac_collect.py`, `scripts/h4_rebaseline.py` (M-5's guard call), and the new and changed tests. No cell value of
any real file is quoted here; the real-file evidence is rule names, column names, declared classes and finding counts.

## Blocking

### B-1 -- the `pair` class rules accept leaks the `pair` rule catches (false pass)

`extended/price_levels.py` `_pair_reason` (lines 606-618), `WHOLE` (line 441), `satisfies` for `bar` (line 597),
`classify`'s pair branch (line 667); pinned as intended by `tests/test_price_level_schema.py::test_the_pair_table`
(line 307).

The brief allowed a schema-declared class only "if a planted price column under a declared name is still caught where
the `level` or `pair` rule can catch it". The class table waives three pair forms by the declared class alone, and the
unchecked classes (`dollar`, `ticks`, `ratio`, `stat`) can hold anything numeric:

1. **A non-whole numerator over any unchecked or whole class at m = 100 is classed.** Only a denominator declared
   `share` is refused. Q-121's leak with its percentage in percent units (`100 * pts / pct`, the guard's founding
   example) is therefore classed whenever the percentage sits under a declared `ratio`, `stat`, `dollar` or `ticks`
   name. The test `test_planted_points_over_a_percentage_in_declared_columns_is_refused` plants the percentage only as
   a fraction under a `share` name, the one form that is refused.
2. **Any numerator over a 0/1 flag is classed.** The stated reason is that "the numerator's own column is judged by
   the level rule". That is false when the flag is sparse. The level rule's share is taken over all of the column's
   non-empty cells, while the pair's share is taken over the flagged rows only. A level written on 10 % of a dollar
   column's rows, where a flag is 1, raises no `level` finding. The `pair` rule finds it, and the schema waives it.
3. **A whole numerator over any class is classed.** A declared `ratio`, `stat`, `dollar` or `ticks` column that holds
   `count / level` reveals the level through `count / b`. The pair rule catches that, and the schema waives it. `bar`
   is listed in `WHOLE`, but `satisfies("bar")` checks only `0 <= v < 5000`, not wholeness. So the stated property "a
   numerator of these classes carries no level" does not hold for `bar` even on its own terms: `level / 4` under
   `fill_bar` over a constant 0.25 under `sigma` is classed.

**Evidence: a small synthetic check.** It used the build's own `h4b_table` and `scan`, had no randomness, and printed
names only. Each plant is found by the unchanged `pair` rule and then classed. Before Q-243 every one was refused,
because the old allow-list had no entry for `h4_units_`/`h4_trades_`/`h4_readings_` files.

| plant | file kind | pair found | classed | refused in file |
|---|---|---|---|---|
| A1 points under `G` (ticks), their percent of the level under `sigma` (ratio) | trades | `100*G/sigma` | yes | 0 |
| A2 points under `r1_p10`, percent of the level under `r1_p90` (stats) | readings | `100*r1_p10/r1_p90` | yes | 1 (an unrelated default-cell coincidence) |
| A3 points under `net_month_1`, percent under `orders_mean` | units | `100*net_month_1/orders_mean` | yes | 0 |
| B1 levels on the 10 % censored rows of `cash_to_first_pass` | units | `cash_to_first_pass/cash_to_first_pass_censored` | yes | 0 |
| B2 levels in `room` on the 10 % `move_moved` rows | trades | `room/move_moved` | yes | 0 |
| C1 `taken_mean` = `obs` / level | units | `obs/taken_mean` | yes | 0 |
| C2 `R` = `stop_ticks` / level | trades | `stop_ticks/R` | yes | 0 |
| D1 `fill_bar` = level / 4, `sigma` constant 0.25 | trades | `fill_bar/sigma` | yes | 0 |

In none of them did a `level` finding fire on the planted columns. Seven of the eight files pass the guard whole.

**What this lets through.** A writer change or bug in `scripts/h4_rebaseline.py` / `extended/h4_audit.py` /
`extended/journey_measures.py` that puts a price-revealing pair under existing declared names would be committed or
pushed. Examples: a range in points beside its percent, or a reference level carried on the censored or moved rows
only. The guard exists to catch exactly that. The module's "where a false pass could still enter" note (line 410)
discloses only columns that are not themselves levels. It does not disclose that pairs the `pair` rule *does* find are
waived by class.

**Why this is not hypothetical scope.** A names-only scan of the PC's finished parts (coin p1 and P-15 p7, three files
each, the guard's sample) shows how wide the class rules are. Every finding was classed: units 190 and 12, trades 31
and 25, readings 8 and 2. The forms include m = 1 `dollar/flag` (48 in one units file), m = 100 `dollar/dollar`,
`ticks/ratio`, `ticks/dollar`, `dollar/count` and `ratio/flag`. Those are the forms above. The class table
pre-waives every other combination of the declared columns as well: thousands of pairs never observed and never
reviewed.

**Remedy.**
- Replace the class-wide `pair` waiver with an **enumerated** list for each kind of exact pair labels (`m*a/b`), each
  with its reason, on the anchored file pattern. Generate it from the real parts' scans and review it, as the
  allow-list's entries are reviewed. Keep the class validation of both columns as an extra condition. Refuse every
  pair not listed.
- Keep the `level` classing (LEVEL_OK, whole cells) and the `be_open` name entry as built.
- Take `bar` out of `WHOLE`, or validate it as whole.
- Add the eight plants above as positive controls under pairs that are not listed.
- State the residual in the row: a leak under exactly a listed pair passes, as it would under an allow-list entry.

A structural check, where the writer fixes the identity, can replace a listed entry. For example, `G/R` could be
required to equal `stop_ticks` cell for cell.

## Minor

### m-1 -- for p6 the recheck cannot tell recomputed or edited files from the computed ones

`scripts/mac_agent.py` lines 749-757. The comparison against the failure marker's sha256 runs only when the marker
recorded them (from Q-243 on). `h4-b-coin-p6`'s marker predates Q-243. For it the only identity is `file_problems`:
each CSV against its manifest, both in the same writable checkout. In a probe on the build's own Mac test world, I
stripped `files` and `log_sha256` from the marker, rewrote a CSV together with its manifest's sha256 (the build's
`_reforge`), listed the run for recheck and woke the agent. Result: exit 0, trace `recheck, guard, push`, and the
pushed blob equal to the forged bytes. The build's tests cover only the new-marker case.

I label this minor, not blocking. The guard still runs on whatever is pushed, so it is not a licence false pass, and
it needs a deliberate rewrite of both file and manifest. Even so, the brief's "never recomputed" cannot be checked for
p6.

**Remedy.** For a marker without `files`:
- require the lead to pin each output's sha256 on master next to the `guard_recheck` entry, taken from a report made
  before the recheck; or at least
- refuse when any output or manifest is newer than the log's `EXIT 0`.

Either way, say the residual in the row.

### m-2 -- the recheck can run on guard code that is not master's

`scripts/mac_agent.py` line 493: the self-update runs only when `held is None`, but `next_recheck` and `recheck` run
either way. With the lock held by another holder that is alive, the recheck uses whatever guard code the agent's tree
has. Module text (l) says "the self-update keeps it master's". Today that errs strict, because an older tree has no
schema. After B-1's fix, a Mac tree still on a1c2dc9's code could pass a recheck that master's guard refuses. A stale
refusal also spends the one try for that origin/master commit.

**Remedy:** recheck only when the self-update ran this wake, or refuse unless
`git diff --quiet HEAD <remote>/master -- extended/price_levels.py scripts/mac_agent.py`.

### m-3 -- the default `schema=True` changes every existing caller silently

`extended/price_levels.py` lines 208, 324 and 337. `scan_table`, `scan_lines` and `scan_path` now drop classed
findings by default. H4's own M-5 check (`scripts/h4_rebaseline.py` line 3221) and `scripts/breakeven_fidelity_2.py`
inherit the schema with no change of their own. The direction is intended, but the row should say it. B-1's
narrowing then applies to M-5 too.

### m-4 -- the writer pin checks names, not meanings

`tests/test_price_level_schema.py` line 375. Each f-string field becomes `[A-Za-z0-9]+`, so a declared name matches
any template such as `{x}_censored`, and no test ties a column's declared class to what the writer computes. B-1's
enumerated list makes this matter less. Say it as a residual.

### m-5 -- the recheck's record dates the recheck, not the computation

`run.json`'s `finished` in a recheck is the recheck's time, beside `exit: 0`. The record names `guard_recheck.failed_when`,
but a reader could take `finished` for the run's end. Name it, or carry the original end time.

## What I tried that found nothing

- **No constant or rule weakened.** `BAND`, `TICK`, `GRID_TOL`, `MOSTLY`, `MIN_HITS`, `SAMPLE_ROWS`, `MULTIPLIERS` and
  `RULES` are unchanged in the diff and pinned by a test. The four rules' code is unchanged above the new
  `classify` call.
- **File-name anchoring.**
  - `fullmatch` on the index's repository path (the hook, `check_tree`, the Mac's `guard()`; M-5 uses the
    root-relative path).
  - Suffixes, prefixes, sub-folders, `vendor/`, case, `.tsv`, unknown baselines, `_p0`, `_p100` and other H4 file
    names are all unmatched.
  - Another writer producing a matching name would still face the header gate.
- **Header gate.** One undeclared, repeated or missing identifying column classes nothing in the file, with notes
  that name only columns.
- **`level` classing.** Only `count`/`day`/`index`/`year` with every sampled cell whole; a level on the 0.25 grid is
  whole one cell in four. The residual (a level rounded to whole under a count name) is disclosed.
- **`name`.** Only `be_open`, and only below the band.
- **`timestamp`.** Never classed. Distance-named columns stay price class.
- **Allow-list.** Classed findings are removed before `apply_allowlist`, so an entry for one goes stale.
- **`id()` sets.** Every finding object stays alive for the set's life, so there is no identity reuse.
- **Recheck gates.**
  - The lead's `guard_recheck` must name a run, and that run must be in `failures_acknowledged`, checked by both
    the schema and the agent.
  - The marker's reason must start with `GUARD_REFUSED`, and its commit must equal the assignment's.
  - The log must end `EXIT 0`; `file_problems`; the file and log sha256 when they were recorded.
  - The guard re-runs with origin/master's allow-list, and `rep.files` must equal the outputs.
  - `update-ref` runs only when the ref is absent; the push goes only to `refs/heads/mac/<run>`.
  - At most one try per origin/master commit; the failure marker is kept.
  - `mac_collect` re-checks the branch independently.
- **Tests run** in the worktree, one process at a time, each under a time limit; the run lock was not touched:
  - `tests/test_price_level_schema.py`: all passed.
  - `tests/test_mac_agent.py`: 182 tests passed, imported into the m-1 probe's run.
  - `tests/test_results_no_price_levels.py`: all passed.

## What I could not check

- The Mac's p6 files and checkout: they are not on this PC, so I could not check whether anything touched them since
  the run (m-1).
- `tests/mac_agent_mutants.py`: not run, because each mutant runs the suite again.
- Values of the pushed JSON (manifests of about 2.7 MB, `run.json`) and the log. The guard scans only `.csv`/`.tsv`.
  This predates the build and is disclosed in the module.
- Rows past the guard's 1000-row sample. This predates the build.

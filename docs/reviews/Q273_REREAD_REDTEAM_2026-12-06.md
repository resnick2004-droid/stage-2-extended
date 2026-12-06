# Red team, full re-read: Q-273 (F-13's exact E-333 levers, part 1 and part 2), wt/wt-fs1 at 5153676 -- 2026-12-06

Tier FULL, cycle 2 of 2 (E-326). I read the whole build, `git diff 9148276..5153676` (16 files, nothing under `vendor/`),
not only the fix `9800e79..5153676`. Against it I held the first review
(`docs/reviews/Q273_REDTEAM_2026-12-06.md`: B-1, B-2, m-1 to m-5), the brief (`docs/briefs/Q-273_2026-12-06.md`, main
tree) and the code the changes call: `survey_parts.k_max`, `route_space`, `slots_of` and `make_schedule`;
`plateau.neighbours` and `beside_neighbours`; `survey.plateau_step`, `read_design` and `memo_key`;
`survey_runner.design_job`; the draft's block and section 7. Scope: the five E-326 blocking classes, everything else
minor. I took no hint from the commit message: each "answered" below is my own check.

## Verdict: **PASS with minors** (stands with readings): 0 blocking, 6 minor

Both blocking findings are answered and none of the minors changes a declared rule.
- **B-1 is answered.** The count of record is E-320 (4)'s again, read on the measured peak. The staggered count is
  labelled exploratory, its steady value is the largest private commit after every call at all three sizes, and no T is
  projected at it.
- **B-2 is answered.** The plateau term of every T row is read at the space's true bound, and the Sobol mean sits beside
  it, labelled as an estimate.
- **The speed fix is exact.** The memo is on a pure function of a `str`, keyed by its full content. The route-space cache
  is local to one call and keyed finer than the survey's own. On the real S1 and cited map, the pre-flight's outputs are
  byte-equal with and without the fix, at 9.9 s of CPU against 113.4 s (measured here, below).
- **Nothing in the diff reaches a blocking class.** It has no leakage, no look-ahead, no false pass, no identity drift,
  no seed collision and no vendored change.

---

## The first review's findings, one by one

| # | answered? | how (checked) |
|---|---|---|
| B-1 | **yes** | `steady_gb` (`scripts/f13_pilot.py`) is the max of `private_mb` (`procmem.private_mb`, `PagefileUsage`) over **every** call row, the world's and the tables' included. `measure` now times `design`, `real` and `baselines` at `SIZES = ("screen", "deciding", "reread")`, and the re-read protocol is the block's `finalists.reread_seeds` on the search-years block. `summary` keeps `w_e = worker_count(peak_gb, ...)` (working-set peak) as `e320_4:MEASURED`, and T is projected at {1, 2, w_e, w_e - 1} only. The staggered count goes to `exploratory_not_e320_4/staggered`, its peak the larger of the working-set peak and `private_peak_mb`; a transient refusal prints a NaN row. `CachedRunner._own_world` loads the survey process's world under the pool's gate (`_call`'s three compute branches, `stress_news` through `_here`) and never waits on a lock no live worker can release. The tests invert the old assertions (`test_the_steady_memory_is_the_largest_commit_...`, `test_the_count_of_record_is_e320_4s_...`, whose positive control is the subset's 2 GB giving 4). The mutant that leaves the survey's own load outside the lock overlaps a worker's load and is killed (`test_the_surveys_own_world_load_waits_...`, ran). A residual is n-3. |
| B-2 | **yes** | `summary` passes `counts["space_bound"]` = 1 + `survey_parts.k_max(space)` as `plateau_reads`, and the mean goes only to rows labelled `estimate_sobol_mean_not_a_bound/...`. The bound is a true bound under the declared rule (radius 1, `axes`, `draws` 0, categoricals `beside`; draft block lines 1126-1128): `neighbours` gives 2 a real or integer lever, `beside_neighbours` gives cells - 1 a categorical, and `k_max` counts exactly that, with conditionals at their parent's richest cell; `memo_key` makes the centre one run on the plateau seeds, hence the 1 +. On the real resolved space the pre-flight printed `reads_max` 56 against `space_bound` 74 (my run, below). Main always passes the counts: a holding pre-flight has `plateau_counts`, because a failure of the rule or of the count appends a refusal. |
| m-1 | yes, with a new trap (n-1) | `result_paths`, `RESULT_NAME`, `--result`. The pre-flight refuses an existing csv or manifest before the block is read (tested). |
| m-2 | yes | `plateau_counts` has its own try block and label (`test_a_plateau_count_refusal_has_its_own_label`). It is tested on `make_space` at section 6's parameters (`test_the_plateau_counts_run_on_the_declared_space`) and reached on the holding branch in every tree. |
| m-3 | answered otherwise, accepted | The tests' role is refused by `DesignRunner`, so the test takes `SVS.COIN_ROLE`, as `survey_runner_child.py`, `test_survey_reading.py` and `topstep_lever_checks.py` do. Nothing is drawn, so there is no seed collision. |
| m-4 | yes | The two assertions are reformatted. |
| m-5 | yes | The pre-flight test is split into four named states. The holding state runs in every tree on an S1 stand-in with no map, with the sentinels and the CPU bound asserted on the path that does the work. A fifth test runs the real S1 and cited map where present. That test **ran here**: wt-fs1 holds git-ignored copies of S1 and the map, and 40 of 40 passed with no skip. |

---

## Minor

### n-1 (minor) -- committing the pilot's result (item 5's purpose) makes four pre-flight tests fail in every tree

**Where.**
- `tests/test_f13_pilot.py`: `test_the_preflight_refuses_cheaply_without_s1`,
  `..._with_s1_before_the_map_is_cited`, `test_the_preflight_holds_cheaply_on_the_work_it_does_in_every_tree` and
  `..._on_the_real_s1_and_the_cited_map`.
- `scripts/f13_pilot.py` `preflight`, whose first step is the m-1 check.

**Evidence.** `preflight()` now refuses first, before the block, when `extended.RESULTS_DIR/f13_pilot_cost.csv` or its
manifest exists (`test_the_preflight_refuses_a_result_already_written_in_seconds` proves this). The four state tests call
`PI.preflight()` and `PI.main(["--preflight"])` with the default name and do not redirect `RESULTS_DIR`. They then assert
`holds`, or a single specific `why`. `results/*.manifest.json` is tracked (105 manifests in `git ls-files results`), and
item (5) exists so that `results/f13_pilot_cost.csv.manifest.json` can be committed.

**What it allows.** No false pass. Once the result lands on master, the pre-commit fast tier fails in every tree on a
correct pre-flight, with "exists" where the state's reason was expected.

**Remedy.** In those four tests, `monkeypatch.setattr(extended, "RESULTS_DIR", tmp_path)`, or pass
`result="f13_pilot_cost_<unwritten>"`, `main` included.

### n-2 (minor) -- the CPU bound does not catch a reversion of the speed fix

**Where.** `tests/test_f13_pilot.py` `PREFLIGHT_CPU_S = 120.0`.

**Evidence.** I ran the holding pre-flight on the real S1 and cited map, two processes, `OMP_NUM_THREADS=1`:
- the build's code: 9.9 s of CPU;
- with the two savings undone (`_flat_str` uncached, one route-space build a design): 113.4 s of CPU.

The bound sits above the pre-fix cost. The sentinels still guard the world load, so the guard can fail. But a
regression of part 2 passes it.

**Remedy.** A bound with a margin over the fixed cost, for example 30 s, which keeps 3x headroom on this machine; or
a separate assertion that `route_space` is built once a slot set on the holding state.

### n-3 (minor) -- the steady memory is the commit after each call, not each call's in-call high-water mark

**Where.** `scripts/f13_pilot.py` `steady_gb`, `timed_call(now=...)`.

**Evidence.** `private_mb` is read after the call returns, so a call's temporaries freed before it returns are not in
it. `private_peak_mb` is the process's monotone high-water mark and only feeds the exploratory peak. The formula
floor((room - (p - s)) / s) assumes every worker sits at s. Several workers inside re-read-size calls at once can each
sit above s.

**What it allows.** Nothing decided: the count is exploratory and no T is projected at it.

**Remedy.** Before a decision row adopts the staggered count, measure each size's in-call peak commit. Use one fresh
process per size reading `PeakPagefileUsage` after a single call, or a sampling thread.

### n-4 (minor) -- the re-read size makes the pilot's own run much longer, and under a stride it is measured smaller

**Where.** `scripts/f13_pilot.py` `protocols` (`"reread"`) and `measure` (`SIZES`).

**Evidence.** The re-read protocol carries 64 seeds against the deciding size's 16 (block, lines 1113 and 1119). So the
pilot's deciding-size part (design, real path, baselines) now runs again at four times its units. `--deciding-stride k`
also strides the re-read call. Its memory reading is then on 1/k of the survey's starts. The rows say so through
`units` and `starts`, and the parameters carry the stride.

**Remedy.** The hand-back's next-pilot command should carry E-333's multiplier arithmetic for this extra part and name
the stride. Any memory row read at a strided re-read should be described as such beside the count.

### n-5 (minor) -- the staggered-load term omits the survey's own load, now taken under the same gate

**Where.** `scripts/f13_pilot.py` `project`, `total += world * (w + 1) / 2`.

**Evidence.** Since part 2 the survey process's lazy world load takes the workers' gate. If it takes the gate between
two worker loads, every later worker is ready one W later. The finish time can then exceed S/w + W(w+1)/2 by up to one
W, so the "upper bound" docstring is short by at most one world load. That is minutes against a multi-hour T.

The same docstring line, "None, the declared bound k_max", omits the centre: the true bound is 1 + k_max. That path is
unreachable from `main` (a holding pre-flight always passes the counts), and declared k_max 75 is at least the space's
74 in practice.

**Remedy.** `world * (w + 3) / 2`, or say so in the docstring; and `1 + sz["k_max"]` on the None path.

### n-6 (minor) -- the pilot now runs the declared design on the survey's re-read seed indices

**Where.** `scripts/f13_pilot.py` `protocols`.

**Evidence.** The pilot, under its own coin role, runs the declared design on the search years at indices 16-79. These
are the indices the survey keeps fresh for the finalists' re-read and the plateau. It reads and writes no outcome: only
seconds, bytes, counts and memory. The screen run's byte size is the only output of a run, and that run is at the screen
size. This is the same standing as the deciding indices 0-15, which the pilot already ran and the first review accepted.

**What it allows.** Nothing, as built. A future change that wrote any run statistic at the re-read size would be a read
of the fresh indices.

**Remedy.** None now. Record it as a limit beside the declaration: the pilot writes no statistic of any run but the
screen run's byte size.

---

## What I tried that found nothing

- **The speed fix is pure, its keys complete, and its outputs byte-equal.**
  - `firm_terms._flat_str` is `lru_cache` on a `str` argument. The function is `" ".join(text.split())`, which reads no
    global and no record, and its value is an immutable `str`. The key is the text itself (equality on the whole
    content). `type(text) is str` excludes subclasses and mutable objects, which take the old path.
  - `modes_terms.s2_note` gives the same expression through `_flat`, including for a non-`str` note.
  - `route_spaces`' cache is a local dict, made per call, so it leaks nothing between pre-flights, spaces or firms. Its
    key is the slots in order, values as given; `slots_of` yields ints, so no 1 versus 1.0 collision is possible. That
    key is finer than `survey_parts.make_schedule`'s own (sorted), so it never serves a build the per-design code would
    not have made.
  - `design_job` only reads the shared space (`expand`, `SR.route`), as the survey's schedule builder already does.
  - **Ran** `scratchpad/pf_time.py`, two processes, on wt-fs1's code with the main tree's S1 and map paths. The kept
    outputs (`holds`, `why`, `sizes`, `steppable`, `plateau_counts`, `candidates`, `seed`, `role`) were **byte-equal**
    with and without the fix (`cmp`; sha256 694e3a05...). The fix's process took 11.9 s of wall; the unfixed one 119.8 s.
  - The test file's mutants (a memo keyed by length; route keys without the counts or without the order) are killed.
    **Ran** `tests/test_preflight_speed.py`: 3 passed.
- **No look-ahead and no leakage.** No changed line reads a bar or a date. The re-read protocol uses the deciding
  protocol's `blocks` (2020-01-02 to 2023-12-29). The pre-flight's sentinels (`load_world`, `authorise`, `cut`) are
  asserted on every state, and the positive control (a pre-flight made to load or authorise) is caught.
- **No false pass in the projection.**
  - The plateau's term without the real path is exact: lever 1, re-checked at `survey.py:2346-2372` (only
    `read_design`, design arm only).
  - The plateau term's positive control: the deciding phase moves with the real path's cost while the plateau's does
    not.
  - A count that is not finite and non-negative refuses.
- **The seed guard.**
  - `MANIFEST_USES` is one exact path, for the pilot's role only. Literals other than the pilot's seed, the seed twice,
    or the seed outside the `seed` field are refused, in both the tracked and the working scan.
  - **Ran** `tests/test_f13_draft.py -k "block_nowhere or manifest or planted"`: 7 passed.
  - The new tests write no block literal: the guard itself passed on the tree.
- **The gate cannot hang and cannot change a value.**
  - `_own_world` acquires in `GATE_POLL_S` steps and gives up once `_workers_alive()` is false. A worker that dies
    holding the lock breaks the pool and the manager terminates the rest.
  - A failed load is swallowed and raised again at the call (the `DesignRunner.world` setter leaves `_world` None).
  - The world loaded is the same object, only earlier.
  - **Ran** `tests/test_survey_parallel.py -k "own_world or own_load or staggered or lazily or initializer or plateau_computes"`:
    6 passed, which includes the dead-lock control.
- **Memory reader.** `procmem.private_mb` reads `PagefileUsage` and `PeakPagefileUsage` from the same
  `PROCESS_MEMORY_COUNTERS`. Its test sees a 64 MB touched allocation. **Ran** `tests/test_procmem.py`.
- **The whole pilot test file.** **Ran** `tests/test_f13_pilot.py tests/test_preflight_speed.py tests/test_procmem.py`:
  40 passed, 0 skipped (wt-fs1 holds S1 and the map, so the real-input state ran).
- **Nothing vendored.** `git diff --stat` lists no path under `vendor/`. The wrapped identity and the route, stop and
  screen identity files are untouched by the diff.

## What I could not check

- The full suite and the fast tier at 5153676. I ran only the targeted tests above, one process at a time.
- The real in-call commit trajectory of a survey worker at the re-read size. That needs the bounded heavy pilot (n-3,
  n-4).
- The draws-state child (lever 2, not built) was not re-run. It is unchanged since 9800e79, where the first review read
  it.

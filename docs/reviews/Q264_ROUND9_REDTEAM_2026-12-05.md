# Red team: Q-264 round 9 on wt/wt-fs1 (878c5fb), 2026-12-05

Reviewed: `git diff fdaa84c..878c5fb` (6fa1a57 is only a merge of master), read in the worktree
`%LOCALAPPDATA%\stage2-extended-wt\wt-fs1`, against the brief `docs/briefs/Q-264i_2026-12-05.md`. The attack is limited
to E-326's five blocking classes. The brief's summary of what the build claims was set aside, and each claim was
checked against the code.

## Verdict: PASS (stands with readings)

No blocking finding. The arms' release (`kept`) cannot change a value: it is a pure projection onto the only keys
`matrices` ever read, and the old `per` list was local to each arm and discarded when the arm returned. The source-pin
memo holds a strong reference to the code object it hashed, so that object's id cannot be reused, and a replaced
function is hashed again. The parse memo hashes every listed source's bytes on each call. The thinned screen leaves
the projection's unit counts at the declared sizes. The minor notes below change no declared rule and no number.

Test run (worktree, `OMP_NUM_THREADS=1 timeout 900 python -m pytest -q -o addopts= -p no:cacheprovider
tests/test_survey_reading.py tests/test_survey_replay.py tests/test_f13_pilot.py`): **44 passed** in about 10.5 minutes, at 878c5fb.

## Blocking findings

None.

## Minor findings

**m-1 (minor) -- under thinning, the projection's worker count and record size come from the thinned sizes.**
`scripts/f13_pilot.py:759-763` (`peak_gb`, `w_e = SPL.worker_count(...)`, `workers`) and `:686` (`sizes_of_run(out)`
on the screen's run). The per-unit costs are scaled to the declared units (`protocols(b, 1, 1)`, `:756-758`;
`project`, `:409-420`). That part is right, and fixed costs spread over fewer units can only overstate the per-unit
cost. Each start runs to the block's end (`survey_reading.py:253`), and `idx[offset::stride*K]` keeps the earliest,
longest start, so thinning biases the per-unit cost up, never down. The peak memory, however, is read at the
measured sizes. The docstring says this (`:15-19`: "a full-size worker's peak is the thinned one plus that growth"),
but no row records it.
- **Failure it allows.** With `--deciding-stride S > 1` (round 8's option, not new), the deciding call's peak
  understates a full-size worker's peak, because `pos` grows with units. `w_e` is then too high, and the
  `total:w{w_e}` projection row understates the feasible T. `--screen-thin` alone does not move the peak while the
  deciding size is full, since the deciding call is the larger one. The `bytes` rows from `sizes_of_run` describe a
  screen run about K times smaller than the declared one.
- **Remedy.** Either label the `e320_4` rows and the `bytes` rows "at the measured sizes" (parameters already carry
  `screen_thin` and `deciding_stride`), or have the lead read the projection at w = 1 and 2 whenever either option
  exceeds 1. This affects the cost estimate, not a result.

**m-2 (minor; pre-existing, not introduced) -- the source pin follows `__wrapped__`.**
`extended/survey_replay.py:167-179`. `inspect.getsource` unwraps `__wrapped__`. A replacement decorated with
`functools.wraps(original)` therefore hashes to the original's source and passes the pin, with or without the new
memo. The memo then stores the wrapper's code object with the original's hash. Behaviour carried by `__defaults__`,
`__kwdefaults__`, `__closure__` or `__globals__` is also outside the pin, as before. The memo adds no hole, because
the first read in a process and every new code object still go through `getsource` exactly as before. The synthetic
probe's result is under "What was tried".
- **Remedy (a later row, outside this build).** Hash `fn.__code__.co_code` and its constants beside the source, or
  refuse a pinned attribute that has `__wrapped__`.

**m-3 (minor) -- the parse memo hands out one shared object, and its key omits the parser.**
`extended/survey_runner.py:156-169`, `:181`, `:197`.
- **The shared object.** `check_sizing` (`:235-242`) now compares a job's sizing, which `base_job` (`:230`) also took
  from `registered_sizing`, against the same object, where before it compared two fresh parses. I checked whether this
  weakens the check. `SizingRule` and `ScalingLadder` are frozen dataclasses whose fields are all tuples, strings,
  ints and floats (vendored `propedge/campaign/sizing.py:61-70, 132-151`), so only `object.__setattr__` could alter
  the shared value. Any `dataclasses.replace` yields a new object that is still compared field by field. The check
  can still fail on every input it could fail on before.
- **The key.** The key does not include `make`'s identity. A test that monkeypatched `orb_kit.params` or
  `score_fv3_grid.sizing_rule` would be served the earlier parse. A grep of `tests/`, `identity/`, `extended/` and
  `scripts/` found no such patch today.
- **Edits mid-run.** `load_rules` was already process-cached in the vendored tree (`propedge/contract/rules.py:212-220`),
  so the memo is no weaker than the vendored behaviour on `rules.yaml`. An edited vendored YAML also fails
  `tests/test_vendor_integrity.py`.
- **Remedy.** One docstring line in `parsed_once` stating that the key omits the parser and the value is shared.
  Optionally, an assertion in `check_sizing` that `sizing is not want` or a fresh-parse equality in the tests (the new
  test already has one, `tests/test_survey_replay.py:174`).

**m-4 (minor) -- the flat-memory test covers the baseline arm only.** `tests/survey_reading_child.py:691-744` measures
retained growth on `baseline_arm` (p14). The design arm and the real arms are covered only by the byte-identity half.
The design arm keeps `pos` by design, since `book_check` reads it. No value is at stake. A reader should not take the
test as a flat-memory proof for `design_arm` or `real_arms`.

**m-5 (minor) -- the byte-identity test compares against a mutant, not against fdaa84c.**
`tests/survey_reading_child.py:728-744`. The "old" arm is `RD.kept = lambda lanes, keys: list(lanes)`. That is a
faithful stand-in, because `kept` is the only change inside the three arms and `matrices` reads only `keys` either
way. The patch reaches all three arms through the module global, so the comparison is not vacuous. `_same` would
accept two empty dicts, but the arms always carry `required_keys()`. A non-emptiness assertion would make that
explicit.

**m-6 (minor, cosmetic).** `scripts/f13_pilot.py:670-672` has a continuation line at column 0 inside `measure`. It is
valid Python but reads as a misindent.

## What was tried that found nothing

- **(a) `kept` drops nothing a reader needs.**
  - In the old code, `per` was a local list in `design_arm`, `real_arms` and `baseline_arm`. Its only reader was
    `matrices(per, required_keys())`, and only the matrices were returned.
  - In `design_arm`, everything that reads `_trades` or `_rows` runs before `kept`, inside the same start's loop:
    `realised_counts` (`survey_reading.py:498`), `positions_of` (`:502`) and `news_log` / `news_add` (`:505`).
  - `real_arms` and `baseline_arm` never read the ledgers.
  - `stress_news` (`:522-554`) builds its own lanes and is untouched.
  - `kept` keeps the same value objects, `{k: u[k]}`, so `float(u[k])` in `matrices` is unchanged.
  - A missing key now raises `KeyError` per start instead of at the arm's end. That is the same refusal, earlier.
  - The gate's keys (`SCR.TABLE_KEYS`, `realised_risk`, `realised_booked`) are added after `matrices` as before.
  - The m-2 wrapped-identity check (`f13_pilot.py:678-685`) still reads the screen's `got` and `direct`. The
    deciding branch's `got = direct = None` (`:668-669`) is read by nothing afterwards; `out = got` is taken only at
    the screen.
- **(b) Source-pin memo and code-object reuse.** `_SOURCE_SHA[name] = (code, got)` holds a strong reference, so the
  memoised object can never be collected and its id never reused. The `is` comparison is therefore sound.
  - Replacing the class attribute with another function gives a new code object, which is hashed again and refused
    (the new test's positive control, `tests/test_survey_replay.py:130-150`).
  - Reassigning `fn.__code__` gives a new code object, which is hashed again.
  - `importlib.reload` gives new code objects, which are hashed again.
  - A planted `source` bypasses the memo for both reading and writing (`:171`, `:176`).
  - The pin comparison against `CACHE_SOURCES_SHA256` runs on every call.
  - Each survey worker process starts with an empty memo.
- **(b) Parse memo.** Every call reads and hashes all five `PARSED_SOURCES`, and all five exist under
  `vendor/stage2/config`. These cover every file the two parses open: `gf.config`, `params("NQ")` →
  `orb_model.yaml`, `FillModel.load` → `fills.yaml`, and `load_rules` → `rules.yaml`. The vendored `CONFIG_DIR` is
  `vendor/stage2/config`.
- **(a) Projection under thinning.**
  - `project` divides each call's wall by that call's measured units.
  - The phases multiply by `screen_starts` and `all_starts` from `protocols(b, 1, 1)`, which is unthinned.
  - The new test checks that the thinned screen is exactly every K-th declared start with the offset kept
    (`tests/test_f13_pilot.py:447-469`).
  - Both options refuse values below 1, in `protocols` and in argparse.
  - `table_keys` reads the protocol's blocks only, so thinning cannot change which candidate the table gate picks.
- **(c) Look-ahead.** Nothing in the diff touches a bar, a feature, an alert time or a level.
- **(d) Held-out leakage.** Thinning only coarsens the stride inside the protocol's one block. `starts_of` still
  refuses any block outside `SEARCH_BLOCK` (`survey_reading.py:246-247`). Nothing is written where a search reads it.
- **(e) Seeds.** No seed is added, changed or derived. The thinned protocols carry the declared seeds unchanged, and
  the new test asserts this. The retained test uses its own two test-only seeds in a synthetic world and never touches
  a role seed of `extended/survey_seeds.py`.
- **(1) The report-as-it-goes line.** `timed_call` emits before it returns (`f13_pilot.py:240-243`), with
  `flush=True`. The test reads the captured output at the start of each later call, and its positive control (emit
  held to the end) fails as it should.
- **Probe** (`memo_probe.py` in this session's scratchpad, synthetic, no bars): with no patch, `cache_source_problems()` returns `[]`. A `functools.wraps(original)` replacement of `TierSizedDraw.out_of_room` returns `[]` on the memo path and also on the fresh `inspect.getsource` path, which confirms m-2 is pre-existing. The memo afterwards held the wrapper's code object, not the original's, and kept a strong reference to it (refcount above the probe's own). Reassigning the function's `__code__` to another function's is refused at once (`TierSizedDraw.out_of_room: its source hashes to ...`). Restoring the original code returns `[]`, after one fresh hash.

## What could not be checked

- The real pilot's memory and wall clock: no real-bar run is allowed here. The lead's rerun is the check of the
  synthetic per-unit figures in the hand-back.
- Whether the profile's ranking in the hand-back matches a real-size design. I reviewed the code changes, not the
  profile text.

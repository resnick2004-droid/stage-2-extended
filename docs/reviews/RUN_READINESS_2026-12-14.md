# Run-readiness audit: combined survey and pre-gate runner (wt/wt-levels @ 3bb2d45), 2026-12-14

Read-only. Code read via the worktree `%LOCALAPPDATA%\stage2-extended-wt\wt-levels`; the draft is
`prereg/DRAFT_F-XX_combined_survey.md` at 3bb2d45 (line numbers = that file). No bars, no result values read.

## Summary table

| # | Question | Verdict |
|---|---|---|
| 1 | 2 workers | **GAP** -- the run is one serial process; the T(2) in the draft is not what runs |
| 2 | Crash and resume | **GAP (severe)** -- no journal, no resume; a kill after the once-record spends the once, nothing is saved |
| 3 | Memory | **RISK** -- `--mem-gb 3` in the run script's docstring is below the measured peak; 2 workers (if wired) need ~7 GB |
| 4 | Disk | **OK** -- outputs small, all in `%LOCALAPPDATA%` clean checkout; C: has 29 GB free. Not stated in the draft (minor) |
| 5 | Late failures | **RISK** -- flatten bundles built at the very end; variants held-out check last; partial emit |
| 6 | Pre-gate runner | **RISK** (1 serial, no resume) but **OK** on the once (no once-record: a killed run can simply be rerun) |

## 1. Parallelism -- GAP

- `scripts/combined_survey_run.py:343-439` (`main`) builds `CE.CombinedRunner`, `CE.EngineReader` and calls
  `CV.run_procedure(rec, spec, ...)` (l.422) in the one process. `grep` over `extended/combined_*.py` and
  `scripts/combined_*.py` for `survey_parallel`, `SPL.`, `WORKERS`, `Pool`, `multiprocessing`, `checkpoint`,
  `CachedRunner`: **no hit** in code (only prose `parts` mentions in docstrings). `extended/survey_parallel.py`
  (943 lines; `WORKERS_ENV`, `RESUME_ENV`, `Journal`) is not imported by any combined module. The only place that
  wires it is F-13's path in `extended/survey.py` (checkpoint dir `RUNS_DIR/survey_checkpoints/<sha>` at
  survey.py:2723-2754, `resume_once_problems` at survey.py:2646).
- The draft claims the opposite: l.819-821 "The parallel phases and the checkpoint (`extended/survey_parallel.py`),
  F-13 section 6's, adopted: byte-identical at any worker count ... journaled and resumable"; l.874-876 "The survey
  runs in clean parts split by disjoint start ranges, each within the house's 8-hour cap at 2 workers"; and the
  step-5 line "one clean run in parts by disjoint start ranges". The run script has no `--part`/start-range argument
  (argparse l.344-350: declaration, go-row, pre-gate, map, map-sha256, preflight only).
- Consequence: wall clock is about T(1), not T(2). The draft's own figures: T(1) = 63.83 h, T(2) = 32.18 h (r10
  rates, l.862); at Q-297a's filled rates T(1) = 94.73 h, T(2) = 47.63 h (l.884), F1 and F2 in force 33.80 h at 2
  workers. Serial is about double each; and the 40 h / 48 h E-326 lines were the T(2) lines. Serial is also far above
  the 8-hour part cap (E-287/E-288) it cites.
- Smallest fix: either (a) wire `survey_parallel` (large, a new build; not a pre-run fix), or (b) re-declare the
  text to say one serial process, recompute T(1) against the lines, and strike "parts"/"journaled and resumable"
  (a declaration change, so before the pin). The lead must decide which before F-16 is pinned; the draft and the code
  must agree.

## 2. Crash and resume -- GAP (severe)

- `main` writes the once-record before any cell (`combined_survey_run.py:384`; `survey.record_once`,
  survey.py:1067-1090: marker created `O_EXCL` + one log line, fsynced). `check_once_record` (survey.py:1053) refuses
  any later run of the same sha if the marker **or** a log line exists.
- No `ended.json`, `EMITTING` mark, journal or checkpoint exists in the combined path. `rec.rows` (the Recorder,
  l.180) and `reader._base_cache`, `reader.arms` are RAM only.
- Windows restart / OOM kill / power loss: no Python `except` runs (`except BaseException` at l.433 catches
  exceptions and KeyboardInterrupt, not a kill or reboot). Result: marker present, no `combined_survey_*` output, no
  failure record, no variants rows. The preflight of any rerun then refuses at l.167-170
  ("REFUSED: the once-marker ... exists: this declaration has run"). The declaration is unrunnable; the hours are lost.
  `survey.resume_once_problems` is not called anywhere in the combined path.
- An in-process exception (a refusal at hour 50) is better handled: `emit_failure` (l.308-325) writes the variants
  rows and a `<name>_failure` record, then re-raises. But the once is spent either way.
- The draft's text on failure after the once-record: l.1357-1359 "Each run once, watched to its exit ... A failed
  check stays on record and is diagnosed by the failure protocol, never rerun until it passes", and l.1096-1105 ("a
  failed seed block is never reused; a successor ... uses a fresh seed block", "a corrected rule is a new rule under a
  new row"). Nothing in the draft covers a **killed process**; it is not treated as a refusal. grep for
  killed/power/restart/OOM/interrupted in the draft: no hit.
- Smallest fix: (a) cheapest and honest: a one-paragraph ruling on record before the run (decision row) saying a run
  killed by the machine, with no result written, is not a "run" and may be re-declared under a new sha with the same
  seeds (seeds are keyed by the coin role, not by the sha, so this changes no draw; check `combined_seeds`); and a
  documented, hand-verified way to retire the old marker (it sits at `RUNS_DIR/combined_survey_once/<sha>.json`,
  outside the checkout by design, so only a ruling not a code change can reuse it). (b) code: journal each reading
  (`Recorder._add`, l.185) to an append-only file under `RUNS_DIR`, and a `--resume` that replays it and passes
  `resume_once_problems`; the procedure is deterministic per cell so replay is sound, but `run_procedure` would need a
  replay hook (a build and a red-team read; probably not before this run). (c) operational: have the lead disable
  Windows Update restarts / sleep for the run (active hours, `shutdown /a` is not enough for forced updates; set
  the policy "no auto-restart with logged-on users" or the metered setting), close memory-heavy apps, and pin the run
  to a UPS-backed power state. The restart history stated in the brief makes this the main risk to the run.

## 3. Memory -- RISK

- Run script docstring: `--mem-gb 3` (combined_survey_run.py:9). `run_lock.py:142` refuses (exit 4) only when the
  *available* memory at the take is below `--mem-gb`; it does not watch during the run and kills nothing.
- Measured peaks: `results/q297_pilot_cost_r2.csv`, machine rows: `peak:at_measured_sizes peak_gb_a_worker` = 2.70 GB;
  exploratory `peak gb_a_worker` = 3.39 GB, steady private 2.93 GB; same file `machine,available,gb` = 3.54 GB, and
  `e320_4 workers` = **1**. `results/f13_pilot_cost_r10.csv`: `world peak_mb` 3443.7, `private_peak_mb` 3507.4 (3.4 GB).
  The draft's own l.876: "the worker count is E-320 (4)'s on the measured peak a worker ... 2 while unmeasured" and
  the measured value now gives **1**.
- So: 3 GB is below the observed worker peak (3.4-3.5 GB). At 2 workers the need is 2 x 3.4 + 2 = ~9 GB (E-320 form:
  min(cores - 2, (free - 2)/peak)); with 3-5 GB free that is 1 worker at best -- which agrees with the serial code,
  and contradicts T(2).
- Additional unmeasured growth (RISK): the single process also holds `Recorder.rows` (all readings), `_base_cache`,
  `arms` for every size, `_rule_bundles['hold']` and later `['flatten']` (4 bundles each, built from bars at
  engine.py:115), and the runner's `_prepared`/`_tables` (survey_runner.py:1164, set at world build). The pilot
  dropped the kept preparations between cells (q297_pilot.py:386 "so a cell's peak is one design's"); I found no such
  drop in `combined_engine.py` / `combined_survey.py` (grep `_prepared|_tables|clear(|gc.` there: no hit). Whether
  the runner releases them itself per job I did not establish; if not, RSS grows over 48 cells plus the re-reads.
- Smallest fix: take the lock with `--mem-gb 4` (not 3) and require >= 5 GB free at start (close apps first); or
  add a light RSS log line per cell (print `psutil`-free: `ctypes` GetProcessMemoryInfo) so growth is visible; a
  worker should also set `--hours` at the true serial figure (a lock older than expected end + 1 h is "STALE").
  If anyone proposes 2 workers, the number must come from E-320 (4) on those rows (1), not from T(2).

## 4. Disk -- OK (minor gap)

- Outputs: `combined_survey_readings|finalists|outcome|failure.csv` plus sidecars, and `results/variants.jsonl`
  rows (combined_survey_run.py:62, 274-305), each a few hundred rows of strings; finalists' playbook text embedded.
  Order of KB to a few MB. No journal or per-cell files exist (no checkpoint). The draft states no size
  estimate (grep GB|disk: no hit) -- minor.
- Location: the clean checkout is under `%LOCALAPPDATA%\stage2-extended-runs\` (extended/__init__.py:23), once-record
  at `RUNS_DIR/combined_survey_once.jsonl` (combined_survey_run.py:82-85) -- outside OneDrive and outside the checkout
  (`once_location_problem`, survey.py:1032 refuses otherwise). Only `run_clean.py --collect` later copies results into
  the OneDrive tree (small). C: shows 29 GB free (97% used) -- fine for these outputs but the clean checkout plus
  logs should not need more than a GB.

## 5. Late failures (reachable only after hours) -- RISK

Found in the run path:
1. **Flatten-rule bundles built last.** `EngineReader.flatten_stress` (combined_engine.py:~392-428) -> `baseline_flatten`
   -> `self.rn.rule_bundles(flatten_rule)` (l.103-117) builds four bundles from the bars for the first time at the
   end of the procedure (section 6 (b): finalists' stress). Any defect there (`build_rule_bundle` refusal, the meta
   `NEWS_KEY` check l.119-124 raising `EngineRefused`, memory for a second set of four bundles on top of the hold
   set) arrives after about all the hours. Smallest fix: a preflight/pre-gate smoke that calls
   `rule_bundles(flatten)` and `baseline_flatten()` on a tiny `last_day` window or a stub, or have the pre-gate run
   (which reads the six baselines already) also build the flatten bundles and print their meta, with the run
   discarding nothing. This is a build/test item (a worker task, light), not a declaration change.
2. **Pages and variants after the procedure.** After `run_procedure` returns, `PBW.render(PBW.write(rn.job(...)))`
   runs per finalist (l.425-428) and `variant_rows` checks `SV.heldout_problems` (l.268-270). A failure in either
   happens after the whole survey; `emit_failure` re-calls `variant_rows` (l.316) which would raise `RunRefused`
   again; this is caught and noted (l.317-318), the failure CSV is still written. Recoverable in the record, but the
   results (`rec.rows` readings) are then lost except the failure's count -- the readings CSV is written only inside
   `emit` (l.283), not on failure. Smallest fix: in `emit_failure`, also write `<name>_readings` from `rec.rows`
   (readings_frame needs `beside`; wrap in try) so a late refusal keeps its readings.
3. **Partial emit.** `emit` writes readings, finalists, outcome, then variants in sequence (l.283-304); a failure
   between them leaves some files and then `emit_failure` finds "exist" names. Low probability; no fix needed beyond
   a note.
4. **Preflight is complete for what it checks (OK):** BEA calendar (`survey_parts.BEA_DECLARED = True` at
   survey_parts.py:852; file `config/calendar_bea_gdp.csv` exists; its sha pin `combined_floor` l.34 checked in
   floor use -- verify the sha equals the file at the run's commit in the preflight smoke; I did not hash it), go row
   (`CV.check_go` + decisions text, l.126-134), map sha, pre-gate verify, clean tree, lock, once-record.
   Go-row parsing happens in the preflight, not late (OK). Variants write last, as the docstring says.
5. **Preflight gap:** it does not call `CE.EngineReader`'s world build or `SV._wave42()`/`load_objective`/`load_calendar`
   (l.393-395) -- those run after the once-record is written (l.384 precedes l.389-395). A failure in `NewsRule.load`,
   `CFL.m3_spec()`, `CE.CombinedRunner(...)`, `SV._wave42()`, `SV.load_objective`, `SV.load_calendar`, or
   `PG.from_rows(pd.read_csv(a.pre_gate))` (l.412) therefore **spends the once with zero cells read** -- the cheapest
   way to lose the declaration. Smallest fix (one line, must be before the pin since `scripts/` code is at the runner
   commit): move `record_once` (l.384-388) to just before `CV.run_procedure` (l.422), after every construction in
   l.389-413, so the once is written only once nothing but cells remain to fail. That is within the "once-marker
   before the first cell" rule. Checked: nothing between l.384 and l.422 reads bars, so the move changes no reading.

## 6. Pre-gate runner -- RISK / OK

- `scripts/combined_pregate.py:92-155` (`main`): serial, single process; no `survey_parallel`, no journal, no resume
  (same grep: no hit). `extended/combined_pregate.py` has no workers either.
- No once-record: its only guard is "the result name is free" in the preflight (l.49-90 region; `write_result` at
  l.150 writes at the end only). A kill therefore loses the hours but does **not** spend a declaration; rerun is
  allowed (failure protocol: diagnose first; a killed process is not a failed check). **OK** on resume-validity.
- Cost: the draft's 8-hour figure I(2) = 8.16-8.20 h (l.862-867, l.884) is the chain's `W (w+3)/2` plus the pre-gate
  row 2.07 h serial **and** the other heavy checks (identities, map re-run); the pre-gate reading itself is the single
  row "before the go row: the pre-gate baseline reading, 2.07 h" (l.858) -- about 2 h serial at r10 rates, which a
  serial run fits. So the pre-gate's serial run is not the 8 h problem; the "8-hour" is the I(2) chain. Say so in the
  note to the lead, and do not rely on 2 workers there either.
- Late-failure risk in the pre-gate: `CE.EngineReader`/`rule_bundles(hold)` build at first baseline call (l.103-117),
  hold set only; the flatten set is not touched by it, so the pre-gate does **not** smoke-test the flatten bundle
  build (see 5.1).
- Smallest fix: none required for resume; add the flatten-bundle smoke to it (5.1), and print peak RSS at exit.

## Proposed TASK_QUEUE lines

- `| Q-299 | scout/lead | Before the F-16 pin: reconcile the combined survey's text with its code (serial process: T(1) vs the 40/48 h lines; strike "parts" and "journaled and resumable", or wire survey_parallel); move record_once (combined_survey_run.py:384) to after all constructions; run.lock --mem-gb 4; a ruling on a machine-killed run (not a "run") |`
- `| Q-300 | wt-levels (light) | a smoke of rule_bundles(flatten)/baseline_flatten and of emit/emit_failure with a stand-in reader; emit_failure to write the readings CSV |`

## What I did not establish

- Whether `survey_runner` frees `_prepared`/`_tables` between jobs (memory growth over the run).
- The BEA file's sha against `combined_floor`'s pin (not hashed).
- The runtime of `run_procedure` itself (read only its call site; did not read combined_survey.py body in full).

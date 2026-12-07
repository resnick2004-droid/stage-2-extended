# Q-266a full re-read after the cycle-1 BLOCK (wt/wt-mac 6995059, parent 3487dc3), 2026-12-07

What I read:
- the fix diff, `git diff 3487dc3..6995059`;
- the whole corrected tool, `git diff 31de98c..6995059`: `extended/fasttier_parity.py` (all 920 lines),
  `identity/fasttier_parity.py`, the plugin (unchanged), `tests/test_fasttier_parity.py`, and the
  `tests/test_topstep_audit_scan.py` change;
- `extended/git_env.clean_env`, `scripts/run_clean.py`'s supply exclusion, and `pyproject.toml`'s pytest settings.

I checked every answer below against the code and by probe, not by the hand-back's word. The worker's claim that
"the conservative rule lists all 252 test files" was reproduced by running `python -B identity/fasttier_parity.py
--scan` in the worktree: 252 listed out of 252 `tests/test_*.py`, 227 of them directly, 569 sites in 103 modules.

The briefed run: `OMP_NUM_THREADS=1 timeout 900 python -m pytest -q -o addopts= -p no:cacheprovider
tests/test_fasttier_parity.py tests/test_topstep_audit_scan.py tests/test_git_env.py`, one process. Result: **92
passed in 184 s**. `git status` in the worktree was empty before and after.

## Verdict: **stands with readings**

There is no blocking finding. B-1, B-2 and m-1 to m-6 are each answered. The five new findings (n-1 to n-5) are
minor. As a measuring tool the branch cannot produce a false "vouched" on this tree. That safety holds at this commit
but is not built into the rule; Q-266b must not inherit the rule as it stands (n-1, n-2, and the last section).

The readings (clarifications; no declared rule changes):
- **R-1.** In Q-266a, `vouched_files` is information only. While the Mac has any platform-only skip, `stands` is
  false and `vouched_files` is empty on every real compare. Examples of such skips: `tests/test_procmem.py`,
  `tests/test_tree_peak_memory.py`, and the kill-on-close and `/proc` tests in `tests/test_fasttier_xdist.py` and
  `tests/test_git_hook_verdicts.py`.
- **R-2.** What this branch measures is outcome parity plus the outcome differences. The platform-branch list
  is a lower bound on what the PC must still run, not an exact set.

---

## The cycle-1 findings, each checked

**B-1: answered** for this branch's scope.
- **"stands".** It is now defined as outcome parity at this commit (docstring 107-109; `outcome_parity` in the last
  line). `uncovered` is defined as outcome-uncovered (110).
- **The scan** (`platform_branch`, 869-903) reads:
  - production code: `extended/`, `scripts/`, `identity/` and the three git hooks;
  - the tests, with docstrings and comment lines blanked;
  - a wide token set (`PROD_PATTERN` 706-713);
  - edges by import (packages on the way included, relative imports, the `scripts/`/`identity/`/`tests/` path roots),
    by file name and by `extended.<name>`, each test transitively and also through the root conftest.
- **The list is pinned.** It is digested into the verdict lines, the two sides' lists must be equal (536-538), and a
  side without the line is incomplete (422-423) and does not hold (307).
- **Never vouched.** `vouched_files` is collected files minus `platform_branch`, and only when the sides stand
  (604-608).
- **My named cases.** I confirmed each is listed in the real scan:
  - `tests/test_git_scan.py`, through `extended/git_scan.py`'s `taskkill` and job-object sites;
  - `tests/test_fasttier_lock.py`;
  - `tests/test_h3a_run.py`;
  - `tests/test_mac_supply.py`'s `symlink` site;
  - `tests/test_fasttier_xdist.py` and `tests/test_survey.py`.

  `test_the_real_scan_lists_the_red_teams_cases` pins them.
- **Tests.** The planted-tree tests can fail. Each asserts exact `branched`, `files` and `why` chains, a plain module
  reaching nothing, an equal-outcomes branch file never vouched, and a digest that changes when a branch is added.
- **Residuals.** n-1 and n-2.

**B-2: answered.**
- `compare` adds a `platform` difference unless the Mac side is `darwin` and the PC side is `win32` (522-525).
- The new test covers PC with PC, Mac with Mac, and swapped sides; each gives the `platform` kind, no stand and nothing
  vouched, while the right order stands.
- With the sides swapped, `uncovered` is still computed in the inverted direction, but nothing is vouched and nothing
  stands. Under `VOUCH_RULE` the PC then runs everything, so no harm follows.

**m-1: answered.**
- Either side's selection other than `FAST_TIER` is a difference (530-532); my probe case, both sides at `records`,
  now fails to stand.
- Unequal `workers` is a difference (526).
- A side not under run_clean is a `clean run` difference (533-535).
- All are tested.
- The clean-run test is only the presence of the environment variable: see n-3.

**m-2: answered.**
- `_git` runs with `GE.clean_env()` (631-635).
- `child_env` also strips git's repository and configuration variables (644-652).
- `test_run_tiers_git_ignores_a_git_dir_in_the_callers_environment` plants `GIT_DIR` and `GIT_WORK_TREE` and still
  gets the checkout's HEAD and a clean status.
- Side effect: n-4.

**m-3: answered.** The docstring (39-58) lists each difference from the hook:
- no rerun at n ≥ 2;
- the plugin;
- the cache provider;
- bytecode;
- the `S2X_*` variables and the hook's `S2X_FASTTIER_TEE` and `S2X_FASTTIER_TOKEN`;
- the BLAS thread;
- what the hook runs that is not the tier.

Equal `--workers` is required on both sides. A test checks the docstring's words.

**m-4: answered.**
- `sys.dont_write_bytecode = True` is set before the package import (identity script, line 32). A test checks the
  statement order and the flag.
- The PC side is stated to run only through `run_clean.py` inside `fasttier_lock.py run` (docstring 25-29). Operational
  remainder: n-5.

**m-5: answered.**
- `PLUGIN_MODULES` makes an import of `fasttier_report` or `fasttier_parity_plugin` an `import:pytest` finding, by any
  of `import`, `from` (absolute or relative), `import_module` or `__import__`.
- The change only adds findings. Nothing was loosened, and no new ALLOW row was needed: the plugin's own
  `from extended.fasttier_report import ...` falls under its existing exact row.
- The new test checks nine import forms, four non-findings (including the `-p` string) and the plugin's own row.
- The full audit-scan file passes (in the 92).

**m-6: answered.**
- New tests cover:
  - same-platform and swapped sides;
  - an equal-outcomes branch file;
  - a non-`FAST_TIER` selection on both sides;
  - unequal workers;
  - a side not under run_clean;
  - a different scan;
  - a missing `platform_branch` line, an empty scan, and an unscanned record;
  - `GIT_DIR`.
- Each asserts the specific kind or the vouched set, so removing the rule it names fails it.
- Missing: n-1's case, a collected file outside the scanned set.

---

## New findings (all minor)

### n-1 (minor). A collected test file the scan never read is vouched for

**Where.** `extended/fasttier_parity.py` 608 and 776.
- `vouched_files = pc.files − platform_branch`, where `pc.files` is every collected file.
- The scan's universe for tests is `(root / "tests").glob("*.py")`: not recursive, and only `test_*.py` can be listed
  (896).
- pytest collects `tests/**/test_*.py` and `tests/**/*_test.py` (`testpaths = ["tests"]`, the default
  `python_files`).

**Evidence.** A synthetic probe, scratch file
`C:\Users\resni\AppData\Local\Temp\claude\197752aa8b2362c7\6f0cd798-5de7-4477-904b-098db415d2bc\scratchpad\probe2.py`.
It plants `tests/sub/test_nested.py`, which imports a module with an `os.name` branch. With both sides standing, the
probe prints:

```
stands True vouched ['tests/sub/test_nested.py', ...]
```

Even a branch in the root conftest would not list that file, because it is not among the scanned modules at all.

**Why minor.**
- Today no collected file lies outside the scanned set: `tests/` has no subfolder `.py` and no `*_test.py`.
- `stands` cannot hold while the Mac has platform-only skips (R-1).
- No output of this branch is wrong on this tree.
- It is a false-vouch route by construction, though, and must not reach Q-266b.

**Remedy (a diff check).**
- Vouch only a file that is both collected **and** in the scan's universe:
  `vouched = (pc.files ∩ scanned test files) − platform_branch`.
- Or make the scan's universe the collected files themselves, read with `rglob`.
- Add a test with a nested test file.

### n-2 (minor). The rule is safe only because of one site; without it the token and edge lists let tests through

**Where.** `extended/__init__.py:23`: `RUNS_DIR = Path(os.environ.get("LOCALAPPDATA", ...))`. The root conftest
imports `extended`, so every `tests/test_*.py` reaches that line, and 25 files are listed only through it.

**The token list (`PROD_PATTERN`) misses platform behaviour this repository depends on.**
- `os.linesep`: the CRLF pin and `scripts/run_with_linesep.py`, E-350 (3).
- `open()` without `encoding`: the default encoding is cp1252 on Windows and UTF-8 on the Mac.
- `os.sep`, `os.pathsep` and `shutil.which`.
- `signal` beyond SIGKILL and SIGBREAK.
- `os.replace` and Windows' delete-while-open semantics under OneDrive.

**The edge list misses:**
- a name built from pieces (`'extended' + '.killer'`);
- `importlib.import_module` on a computed name;
- the vendored tree (`vendor/`), which tests run in child processes and which the scan never reads.

**Evidence.** The same probe, with no conftest site. `tests/test_eol.py` (`os.linesep`), `tests/test_dyn.py`
(a computed import) and `tests/test_sub.py` (`-m 'extended' + '.killer'`) are all vouched, although each reaches a
branch.

**Why minor.** At this commit the LOCALAPPDATA site lists every file, so no false vouch is reachable (R-1).

**Remedy.**
- Here: one line in the docstring, saying the vouched set's safety at this commit comes from that site and is not a
  property of the rule.
- Q-266b: see the last section.

### n-3 (minor). `clean_run` checks only that a variable is present

**Where.** `extended/fasttier_parity.py` 690: `"clean_run": "S2X_CLEAN_RUN" in gone`. Any value counts (probe:
`child_env({"S2X_CLEAN_RUN": "anything"})` removes it, so `clean_run` comes out true).

**What could go wrong.** A hand-run side with the variable exported passes the `clean run` check. It must still show a
clean tree at the same commit, so this is minor.

**Remedy.** Read the repository's own stamp: `extended.clean_stamp.problem(root)` (Q-239), the check that the run
really is this checkout's run_clean run.

### n-4 (minor, safe direction). Stripping git's configuration variables also removes run_clean's supply exclusion

**Where.** `_git` uses `GE.clean_env()`, which removes `GIT_CONFIG_COUNT` and the `GIT_CONFIG_KEY_n`/`VALUE_n` pairs.
run_clean's supply (`supply_env`, `scripts/run_clean.py` 615-631) excludes the supplied, non-ignored files through
exactly those variables.

**What could go wrong.** A parity run carrying a `supply` shows its supplied files as changed. Both `clean_before` and
`clean_after` are then false, so the side never holds. That is a false difference, never a false parity.

**Remedy.** State that the parity assignment carries no `supply`, or pass the run's exclude file to `_git` explicitly.

### n-5 (minor, operational). The PC side's lock slot does not record its worker count

**Where.** `python scripts/run_clean.py ... -- python scripts/fasttier_lock.py run -- python
identity/fasttier_parity.py --workers N`. Only `scripts/fasttier_xdist.py` writes its n into the slot record
(`record_own_workers`).

**What could go wrong.** With N > 1, the slot is counted at the serial reserve, so a hook's tier admitted beside it
under-reserves memory. Outcomes are unaffected.

**Remedy.** Either use `--workers 1` on both sides for the measurement, or record N in the slot (`L.record_workers`)
before the tier starts.

## Anything new in the five blocking classes: none found

- **Held-out or confirmation leakage; look-ahead.** The scan reads only `.py` sources under `extended/`, `scripts/`,
  `identity/` and `tests/`, plus the hooks. No bar, atlas, result or record is read. The tier is the hook's own
  selection.
- **Math, EV or false-pass.**
  - `stands` still needs every earlier condition, plus the two platforms, `FAST_TIER`, equal workers, clean runs and
    equal scans.
  - `vouched_files` is empty whenever the sides do not stand.
  - The platform-branch chunking makes the side incomplete if a chunk is lost, and an unscanned record does not hold.
  - The only false-vouch routes found (n-1, n-2) are unreachable on this tree.
- **Engine or rule identity drift.** No engine, rule or vendored file was touched (the diff stat lists 4 files, none
  under `vendor/`).
- **Seeds and randomness.** None.
- **The audit scan.** The change only adds findings, and its positive and negative cases pass.

## The lead's question: is listing all 252 files correct for a measuring tool?

**Yes, for Q-266a.**
- A Mac pass that vouches for nothing cannot be a false pass.
- The tool still measures what Q-266a is for: outcome parity, the platform-only skips, and the outcome differences.
- I checked that the statement "every collected file is listed" is true here:
  - `testpaths = ["tests"]`;
  - there are no nested or `*_test.py` files;
  - 252 of 252 files are listed.

**It is not safe by construction.** It depends on n-1 (unscanned files) and on n-2 (the one LOCALAPPDATA site).

**What a finer rule for Q-266b would need** (not this branch's):
1. **Measure what ran, per test, on both machines** instead of inferring it from tokens. Use per-test line or arc
   coverage (coverage.py with a dynamic `test_function` context and `COVERAGE_PROCESS_START` for child processes,
   since many tests run scripts in subprocesses). Cover the repository's code **and** `vendor/stage2`, on the PC and
   on the Mac at the same commit.
   - A test is vouched only if, restricted to modules that contain a platform site, its executed arcs are **equal** on
     the two machines: the same arm taken.
   - A test that runs a shell hook (`scripts/pre-commit`, which coverage cannot see) stays PC-only by name.
2. **Make the scan's universe the collected node ids** (n-1), and never vouch a file nobody read or traced.
3. **Widen the token list.** It is still needed as a trigger to re-measure, and should cover environment-dependent
   behaviour: `os.linesep`, default encodings (`open` without `encoding`, `locale`), `os.sep`/`os.pathsep`,
   `shutil.which`, `signal`, `os.replace` and delete-while-open, `Path.home`/`tempfile`, path length. Built names and
   computed imports are edges to treat as "unsure, so list".
4. **Pin the map.** Pin the coverage-derived map by the sites' digest (`sites_sha256`, already in the lines) and by the
   package set. Treat `packages_sha256` as a difference, not a note, because numpy or numba on arm64 against x86-64
   can change a tolerance-bound assertion. Any change of either digest re-measures, and until then the PC runs
   everything.
5. **Cost (E-333 arithmetic).** About one coverage-instrumented tier per machine (perhaps 1.5 to 3 times the tier's
   35-150 minutes) per map refresh, not per commit. A refresh is needed only when `sites_sha256` or the packages
   change. Wall-clock is well under 48 hours. It is heavy on the PC and runs as a check on the Mac.
6. **Remove the dependence on `extended/__init__.py`'s import-time read.** A dynamic rule does this by itself: a test
   that never uses `RUNS_DIR` executes the same arcs on both machines.

## What I could not check

- A real darwin run of the new scan. I expect the same 252, since the same commit's sources are scanned, line endings
  stripped. I did not run it.
- Whether the real tier's `not_passed` listing fits the budget now that the `platform_branch` line takes one or two of
  the 20 lines. If it does not fit, the side does not hold: safe, but unusable. Settling it needs one PC run of the
  tool (heavy, about 35-150 min), the lead's to assign.

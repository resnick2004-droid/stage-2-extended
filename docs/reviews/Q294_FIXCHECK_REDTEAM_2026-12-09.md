# Q-294 fix check, red team (2026-12-09): F-14's trigger-screen build, commit 5be1c24 over 04e7ae6

**Verdict: PASS. The build stands with readings.** B-1 and B-2 are answered in full. m-1, m-2, m-5, m-6 and m-8 are
answered as their diffs show. I found no new blocking finding and three new minor notes (n-1 to n-3). None of them
changes a declared rule or a number. This was cycle 1 of 2 under E-326, and nothing goes to the operator.

**Target:** `git -C %LOCALAPPDATA%\stage2-extended-wt\wt-features diff 04e7ae6 5be1c24`. It touches 6 files:
`extended/ts_freeze.py`, `ts_runner.py` and `ts_screen.py`, and `tests/test_ts_sources.py`, `test_ts_runner.py` and
`test_ts_calibration.py`. Nothing changed under `vendor/`, `identity/`, `config/` or `results/`, and the worktree was
clean at 5be1c24.

I checked against prereg F-14 as pinned in E-381 on master. The brief named what to check. It did not pre-judge the
outcome, and I took no conclusion from it.

This is a full re-read of the corrected code for B-1 (the harness, the planted controls, the gap control) and B-2
(run 2's build path and the per-pick recompute). The minor items get a diff check only.

---

## B-1 (was blocking: a look-ahead guard that could not fail). Answered.

**What changed.** `tests/test_ts_sources.py:103-192`, `_check_cuts`:

- **The cuts.** It now cuts at every offer's own `alert` and `decision`, on every day of the series. On the three
  CUT_DAYS it adds the fixed clock cuts, with and without a news window. Each cut is built once, and every source is
  compared at it.
- **Later days.** The series is truncated after the day it reads (`upto`). A source that reads a later day, or fits
  a normaliser on the whole sample, therefore also changes.
- **Not vacuous.** Each source must compare at least one offer at a cut on its own alert (`counts[n][1] > 0`).
- **Planted controls.** `leaky_bars` restamps every bar one minute earlier, so at alert a a source reads the real bar
  stamped a. It is planted under replace and under delete for pdhl, vwap beyond and reject, sweep pd and on, gap,
  ext, vsurge, p14 and rl3, beside `LeakyExt`.

**What I re-read and ran:**

1. **The boundary.** `hhmm(slot)` maps slot 960 to 09:00, the same as `W.slot`. The cut at slot s removes the bars
   stamped at or after clock(s), which are indices s + 1 and up. An honest read at alert s is index s, the bar
   stamped s - 1. So the cut sits exactly between what is allowed and the leak.
   `test_the_leaky_bars_are_one_bar_ahead` holds `lk.c[i, a] == h.c[i, a + 1]`.
2. **My original code-level leaks through the new harness.** `leak_probe3.py` in the scratchpad runs synthetic
   stream-1 series only. These are the leaks of my first review's table, which are not the test's own restamp: every
   day array shifted one column inside the source.

   | leaky source | replace | delete |
   |---|---|---|
   | pdhl, vwap s/1/beyond, vwap d/1/reject, vwap d/2/beyond | caught | caught |
   | vwap s/3/reject (compared 0 offers before) | caught | caught |
   | `Sweep("pd", 15)`, `Sweep("on", 5)` (both missed before) | caught | caught |
   | a partial leak, only the closes one bar ahead (the close-back scan reading `c[k + 1]`) for sweep pd 15 and on 5 | caught | caught |

   An honest `VWAPBand("session", 3, "reject")` passes and now compares 23 offers, against 0 before.
3. **Where each control fails.** `ctrl_origin.py` checks that every one of the 20 planted controls fails at the
   harness's own offer comparison. The assertion's argument names the source, the day, the cut and the mode. None
   fails on an incidental AssertionError. The test itself does not pin this, which is n-1.
4. **The gap control's constructed threshold.**
   - **How g is made.** `gap_control` computes g from the leaky build only. On the day where the leaked 08:30 bar
     moves the leaky |gap| most, g is set halfway between that |gap| with and without the bar (g = 0.0955 on this
     series).
   - **It cannot make the honest source pass.** Nothing in the honest arm depends on g's choice. An honest `Gap`
     reads the 08:30 mark, built from bars up to 08:29, so it passes at any g. Its pass at this g
     (`test_the_gap_controls_threshold_passes_honestly`) is a sanity check and also compares offers (> 0). The
     every-source regression keeps `Gap(0.01)`, not the constructed g.
   - **What the construction does.** It makes the leak's effect visible under `delete`. There the leaked bar is
     merely absent and the 08:29 close stands in, so a one-bar gap leak only shows where |gap| crosses g. The
     docstring says so openly.
   - **The control is not trivially caught.** It still needs the harness to cut at the gap's own 08:30 alert on that
     day and compare. It was caught on 2021-03-17, which is not a CUT_DAY, so the per-offer cut did the work.
   - **The regression's own power on a gap code leak.** I ran `Gap(0.01)` under the restamp. It is caught under
     `replace` (2021-03-15, 08:30) and not under `delete` (64 offers compared). So a future one-bar leak edited into
     `Gap` merges red through the `replace` mode of `test_shift_invariance_every_source`. Not a finding.
5. **No look-ahead added by the fix.** The production sources are unchanged in this diff.

**Which earlier remedies this answers:** remedy 1 (cut at each offer's alert and publish time, every day), remedy 2
(fixed cuts kept), remedy 3 (a planted one-bar control per bar-scanning source, extended to gap, ext, vsurge and the
wrappers) and remedy 4 (non-vacuity asserted per source).

## B-2 (was blocking: per-pick copies never recomputed). Answered.

**What changed.**

- **`extended/ts_runner.py:573-596`.** `pick_record(v, sa)` is now the one constructor of a pick's record. Run 1
  writes `[pick_record(by_id[p["variant"]], sa) for p in picks]`. `check_pick_fields(freeze, sa)` refuses unless
  every frozen pick, as canonical JSON, equals `pick_record` of the recomputed stage A. That covers every key: an
  edited `cutoff`, `k_values`, `threshold`, `k_name`, `w`, `axes`, `category` or `exposed`, an added key, and a pick
  off the grid.
- **`:628-629`.** The check runs after `check_fields` and before `door.finish(gc)`, so it comes before any `ts_rank`
  grant or ranking-year bar.
- **`:645-650`.** Run 2 builds each pick from `sa` alone: `build(v, sa, gr, cutoff=sa["cutoffs"].get(v.id))`, with
  `kv` from `sa["k_values"]`. `p = frozen[x]` is still bound but never read. Run 2 no longer reads
  `freeze["stage_a"]`, and its equality to `sa` and to run 1's manifest is still enforced by `check_fields`.

**The tests.**

- `test_run2_refuses_a_picks_own_field_edited[cutoff|k_values]` forges one pick's own cutoff, then its own k. It
  leaves `stage_a` untouched and re-pins the freeze sha in the manifest and the row. It is refused by the
  `check_pick_fields` message specifically (`16 (e).*does not equal its recomputation`), so the forgery got past
  (a) to (d), `check_picks` and `check_fields`. The ledger then holds no `ts_rank` line.
- `test_pick_records_come_from_stage_a` checks that run 1's own picks pass the same recompute.

**Both of my remedies are taken:** remedy 1 (trade on the recomputed stage A) and remedy 2 (refuse any per-pick
difference), with remedy 3's planted test.

## The minor items, checked against their diffs

- **m-1: answered.**
  - `ts_runner.py:618-620` refuses `asked != list(frozen)`, a subset or a reorder, before the `ts_choose` recompute.
  - `ts_freeze.check_list(frame, freeze)` refuses a result whose pick rows are not the freeze file's, id for id and in
    order. Run 2 calls it with the freeze file.
  - Both are tested (`test_run2_refuses_a_subset_or_reorder_of_the_picks`, which asserts at least 2 frozen picks so
    the reorder is not vacuous).
- **m-2: answered.** `pd.read_csv(..., float_precision="round_trip")` at `ts_runner.py:609`, the only `read_csv` in
  the `ts_*` code.
- **m-5: answered.**
  - The docstring now matches the code: stream 1 only, each case in its own disjoint range.
  - The pool comparison moved from 500,000 + j, which was `TEST_ROLES`' fifth base, to `I_POOL` = 900,000. W3 no
    longer reuses W2's index 1001; it is now on 1006.
  - I checked every stream-1 index across the modules, and the ranges are disjoint:
    - the sources' series: 0;
    - the cut walks: 10,000 + day x 1441 + slot, at most about 45,400 on 25 days;
    - the runner: 2000 and 2001;
    - the measurement: 3000 and 3100 to 3199;
    - the calibration: 1000 to 1006, `TEST_ROLES` from 100,000 to below 700,000, and 900,000 + j.
  - The positive control's planted and null halves now share index 1002, a paired draw, as the docstring says.
  - The same (day, slot) key is used for the same role (that cut's replacement walk) by the regression, the leaky
    controls and the honest gap test. Same role, so no seed collision.
- **m-6: answered, and checked against master's real log.**
  - `TSS.check_pin` (`ts_screen.py:103-116`) does two things. It refuses a text whose LF sha256 is not
    `DECLARATION_SHA256` (b0282fdd...f464). It also refuses when any DECISIONS.md match of the pattern
    `` `prereg/F-14_trigger_screen.md` sha256 `<64 hex>` `` carries another sha.
  - On master's real `DECISIONS.md` (857,506 bytes), `pinned_text(master root)` **passes**, and the pattern finds
    exactly one sha, b0282fdd...f464. E-381's second sha, fda48856...764c, is written after
    `` `prereg/DRAFT_F-TS_trigger_screen.md` ``. The regex binds a sha to the F-14 path immediately before
    `sha256`, so it does not pick up fda488.
  - E-385 names the F-14 path with no sha. The worktree's own log has no E-381 row yet, so the constant governs
    alone, as documented.
  - `seed_block`, `declared_grid()` and `check_count` (a text passed in included) all go through the pin first.
  - The planted-table test now asserts two things: the pin refuses first, and `declared_grid` on its own still
    refuses the miscount. The table guard keeps its test.
  - The format's narrowness is n-2.
- **m-8: answered.** The staged manifest records `booked_for_cutoff_only` (the count), `_ids` and a note. The list
  is `needs_cutoff(v) and v.id not in stage_of`, which is exactly the ticket brackets booked in stage 1 and never
  read.
- **Not in this commit, and not asked here: m-3, m-4, m-7 and m-9.**
  - m-3 still gates Q-294b. Section 12's beside columns and `results/variants.jsonl` must land, or the trades be
    persisted, before run 1 is run once.
  - m-4: the lead's master merge must re-run the suites.
  - m-7 and m-9 are interpretations for the lead to record.

---

## New findings

None is blocking.

- **n-1 (minor).** `tests/test_ts_sources.py:223-231`, `test_a_one_bar_look_ahead_is_caught`, uses a bare
  `pytest.raises(AssertionError)`. An incidental AssertionError raised inside a source, the feature library or the
  restamp would satisfy the control without the harness catching anything. Today all 20 controls fail at the
  harness's comparison (`ctrl_origin.py`), so no number or rule changes. **Remedy:** match on the source name in the
  harness's assertion tuple, for example `match=rf"\('{name}',"`.
- **n-2 (minor).** `extended/ts_screen.py:103`, `_PIN_ROW`. Only the exact form
  `` `path` sha256 `hex` `` is matched. A re-pin row written as `` `path` (LF sha256 `hex`) ``, or without
  backticks, passes unseen. I confirmed this with a synthetic row. This is defence in depth only: the governing check
  is the text against `DECLARATION_SHA256`, with `tests/test_declarations_fixed.py` beside it. **Remedy, optional:**
  accept the path followed within the same table cell by any 64-hex sha, and exclude a sha that follows another
  path.
- **n-3 (minor, a workflow note under E-384 (6)(c)).** `key()` and `seed_block()` now read DECISIONS.md on every call
  (about 3.3 ms each, measured). That puts `test_ts_calibration.py` in the records tier, and its marker was added
  correctly. `test_ts_sources.py`'s every-day harness now takes about 75 s of its 100 s. A records-only commit
  therefore runs the `ts_*` records modules, roughly 4 minutes on this machine, plus the rest of the records tier. The
  lead should check that the records-only commit stays under the 10-minute alarm.
  - Production cost is negligible: the calibration passes the block explicitly.
  - Do not drop any look-ahead test from the commit tier to save time (E-384 (2)).
  - **Remedy, optional:** cache `seed_block()` per process, keyed by the two files' mtimes, or run the
    DECISIONS.md scan once at each CLI entry instead of in `key()`.

## What I tried that found nothing

- **Code-level one-bar leaks** in pdhl, the four vwap settings (including the b = 3 reject setting), sweep pd and on
  (whole-array and close-only), and gap at the regression's 0.01. Each is caught by the fixed harness in both modes,
  except gap at 0.01 under delete. That gap case is caught under replace, and it is by design (B-1, item 4).
- **Whether any control passes on a stray assertion.** It does not; all 20 fail at the harness.
- **The honest sources under every own-alert cut and every fixed cut.** All pass, each compares offers, and each has
  at least one own-alert cut with a comparison.
- **B-2's forgery threat model** (a forged freeze, manifest and row, with stage A untouched and one pick's own field
  edited). It is refused before any ranking-year read. Run 2 no longer has any read path to a pick's own copies.
- **Ranking-year and held-out leakage introduced by the fix.** None. No date span, grant or reader changed. The m-1
  refusal and the per-pick recompute both come before the `ts_rank` grant.
- **Seed reuse.** The stream-1 index ranges listed under m-5 are disjoint, and no test draws a production stream.
- **m-6 against master.** It passes, and it is not fooled by E-381's second sha.

## Tests run

All runs were on the worktree at 5be1c24 (clean), with `OMP_NUM_THREADS=1`, one process at a time, under `timeout`.

- `tests/test_ts_sources.py`: 41 passed in 100 s.
- `tests/test_ts_runner.py tests/test_ts_calibration.py tests/test_ts_stats.py tests/test_ts_book.py
  tests/test_ts_draft.py`: 59 passed in 161 s.
- Probes, all on synthetic stream-1 bars with no real bar, in
  `C:\Users\resni\AppData\Local\Temp\claude\197752aa8b2362c7\6f0cd798-5de7-4477-904b-098db415d2bc\scratchpad\`:
  - `leak_probe3.py` (code-level leaks);
  - `ctrl_origin.py` (where each control fails, and the gap's g);
  - `pin_probe.py` (`check_pin` on master's and the worktree's DECISIONS.md, plus row formats);
  - `key_time.py`.

## What I could not check

- **The records-tier wall time on a records-only commit (n-3).** Not run, because it is outside the `ts_*` modules I
  was allowed to run.
- **`tests/test_records_marker.py`'s verdict on the new marker in `test_ts_calibration.py`.** Not run, for the same
  reason. The scan should now name the module through the `ts_screen` reach, and the marker is present.
- **The production providers, which do not exist yet** (k\*(w) and the news windows), and the R = 2,000
  calibration. These are unchanged from the first review and belong to Q-294b and the lead's clean run.

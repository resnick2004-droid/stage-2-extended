# Q-294 build red-team review (2026-12-09): F-14's trigger screen, commit 04e7ae6 over 6eb8cfc

**Verdict: BLOCK** (2 blocking findings, both small to fix; 9 minor notes). The build adds no leak, no bar read and no
seed collision, and the engine and rule identities are unchanged. Two declared guards do not hold as written:
**B-1**, the shift-invariance harness cannot catch a one-bar look-ahead in `sweep`; **B-2**, run 2 trades on per-pick
copies of k and the cutoff, and section 16 (e)'s recompute never checks those copies. Per E-326 this is the build's
first BLOCK cycle. A full re-read follows the fix.

Target: `git -C %LOCALAPPDATA%\stage2-extended-wt\wt-features diff 6eb8cfc 04e7ae6` (21 files, +4455/-5), against
`prereg/F-14_trigger_screen.md` at 6eb8cfc (LF sha256 b0282fdd...f464, checked) and the brief
`docs/briefs/Q-294_2026-12-09.md` with the lead's two additions (the staged fallback, `--workers`). I read the brief
for scope only and did not take its framing as a conclusion. Blocking covers the five material classes only
(E-326); everything else is a minor note.

---

## Blocking findings

### B-1 (blocking: look-ahead guard that cannot fail) -- the shift-invariance harness misses a one-bar leak in `sweep`

**Where:** `tests/test_ts_sources.py:45-46` (`CUT_DAYS`, `CUT_TIMES`), `:101-123` (`_invariance`), `:143-157` (the only
positive control, `LeakyExt`, a five-minute mark shift).

**What is wrong:** the harness cuts at eight fixed clock times on three days. It does not cut at each offer's own
alert. Suppose a source reads one bar too far, so at alert a it reads the bar stamped a (still open at a). Only an
offer whose alert equals a cut time sees a replaced bar. All other compared offers read untouched bars, so the test
passes. Declaration section 6 asks for the test "over many alerts"; feature-rules section 2 cuts "at or after the
alert".

**Evidence (a synthetic probe, stream-1 series of the test itself, no bar read):** each leaky source below sees the
day arrays shifted left by one column, so at alert a it reads the bar ending a + 1.

| leaky source | `replace` | `delete` |
|---|---|---|
| `PDHLMarket` | caught | not caught (10 offers compared) |
| `VWAPBand("session", 1, "beyond")` | caught | caught |
| `VWAPBand("day", 1, "reject")` | caught | not caught (34 compared) |
| `VWAPBand("session", 3, "reject")` | not caught (**0 offers compared**) | not caught (0) |
| `Sweep("pd", 15)` | **not caught** (10 compared) | **not caught** (10) |
| `Sweep("on", 5)` | **not caught** (19 compared) | **not caught** (19) |

So `test_shift_invariance_every_source` **passes for a `sweep` that reads its close-back bar one minute early**. That
is a real look-ahead, since the sweep's event is "known only at the close back inside", and the guard cannot fail on
it. The honest offers on the cut days rarely land on a cut slot: `pdhl` 0 of 1, `sweep_pd` 0 of 1, `sweep_on` 0 of 2,
`ext` 0 of 7, `p14` 0 of 28. The `replace` catches above depend on the replacement walk sitting about 4,000 points
lower, which happens to trip a level at the cut. They do not come from the design of the harness.

**What it allows:** a later edit to `ts_sources.Sweep`, for example the close-back scan starting at `k = j + 1` with an
off-by-one alert, or reading `c[k + 1]`, merges green. The screen would then rank a sweep pick whose excess includes
the bar it trades on.

**I read the current code as leak-free.** `Sweep.offers` emits at `back` after reading bars up to `back`
(`extended/ts_sources.py:318-343`). `PDHLMarket` and `VWAPBand` read `c[a]`, the bar stamped a - 1. The defect is in
the guard, not in the sources.

**Remedy:**
1. Cut at every honest offer's own alert, and at its publish time for a ticket, on every day of the series. Compare
   the offers with alert at or before the cut, under both `replace` and `delete`.
2. Keep the fixed cuts as well, for the session's first minutes, the roll and DST.
3. Add one planted one-bar positive control per bar-scanning source (`pdhl` market, `vwap` beyond and reject,
   `sweep`), each asserted to fail, beside `LeakyExt`.
4. Assert that each parametrised source compares at least one offer. The b = 3 `reject` case above compared none.

I probed remedy 1 (cut at each honest offer's alert, every day of the series): the leaky `Sweep("pd", 15)` is
caught under both `replace` and `delete`, and `Sweep("on", 5)` under `delete`. The honest sources pass. So the
remedy has teeth, and it costs about one series rebuild an offer, which is light.

### B-2 (blocking: a declared freeze refusal not built for the fields run 2 uses) -- per-pick `k_values` and `cutoff` are never recomputed

**Where:** `extended/ts_runner.py:620-622`, where run 2 builds each pick from `p.get("cutoff")` and `p["k_values"]`,
the pick's own copies in the freeze file. `extended/ts_freeze.py:50` and `:204-224`: `check_picks` compares only
`(variant, category, exposed)`, and `check_fields` compares only `freeze["stage_a"][f]` for `STAGE_A_FIELDS`.

**What is wrong:** section 16 (e) says "**every field** of the freeze file is recomputed and equal". It names the
brackets' k_1, k_2 and k\*(w) and "RL3's cutoffs". Section 17 asks for a planted test with "a different `rl3` cutoff:
... the recomputed cutoff differs". The build recomputes and checks `stage_a.cutoffs` and `stage_a.k_values`. Run 2
never reads those. It trades on `picks[*].cutoff` and `picks[*].k_values`, which nothing checks against them.

**What it allows:** take a freeze file, run 1 manifest and freeze row forged consistently, the threat model section
16 and section 17 guard against. Leave `stage_a` untouched and change one pick's `cutoff`, for example 14:30 to 10:00,
or its `k_values`, for example a k chosen after a look at 2022-2023. Each of (a) to (f) then passes:

- (a) to (d): the files hash to the forged row;
- (e) picks: the ids are unchanged;
- (e) fields: `stage_a` is unchanged;
- (f): the ledger is clean.

Run 2 then trades the pick at the edited bracket. `tests/test_ts_runner.py:337-360` plants the edit in
`stage_a.cutoffs`, so it cannot see this.

**Remedy:**
1. In run 2, build each pick only from the recomputed stage A: `sa["cutoffs"][v.id]`, and
   `sa["k_values"][k_key(s, v.k, v.w)]` for each session.
2. Or keep the copies and have `check_fields` (or a new `check_pick_fields`) refuse unless every pick's `cutoff`,
   `k_values`, `threshold`, `k_name`, `w` and `axes` equal what the recomputed stage A and the variant id give.
3. Add the planted test: a pick's own cutoff changed, with the row re-pinned.

---

## Minor notes (no declared rule or number changes; fix and diff-check)

- **m-1** (`extended/ts_runner.py:590-593`, `extended/ts_freeze.py:230-244`). `run2(..., variants=...)` accepts a
  strict subset of the frozen picks. The list's guard only re-ranks the pick rows that are in the file, so a dropped
  pick never shows. The production CLI passes no subset, and the subset is chosen before any ranking-year read.
  **Remedy:** refuse `asked != frozen`, and have `check_list` also check that the file's pick rows equal the freeze
  file's picks, id for id.
- **m-2** (`ts_runner.py:585`, `ts_freeze.py:165-174`). Run 1's CSV is re-read with pandas' default float parser.
  It can differ from the written repr by one ulp, so `check_picks` can refuse falsely on a near-exact tie. It is
  never a false pass. **Remedy:** `pd.read_csv(..., float_precision="round_trip")`, as `scripts/q108_calibrate.py`
  does.
- **m-3** (`ts_runner.py:294-313`). Section 12's beside columns are not built: per year and per volatility tercile,
  realised reward-to-risk, dollars at one MNQ and one NQ, stand-aside days by reason, the resting fill-bar stop-touch
  share, per-side per-year for picks, the p-value at LB's level, and `walk_net` beside r0. `results/variants.jsonl`
  (section 8; CHARTER 3.3 (f)) is not written either. Nothing decides on these. But run 1 is run once and keeps no
  trade-level data, so they must land before Q-294b unblocks run 1, or the trades must be persisted.
- **m-4** (the commit message). The brief asked for one master merge before the single commit, and none was made.
  The lead's merge must carry it, with a re-run of the suites.
- **m-5** (`tests/test_ts_calibration.py:19-20`). The module docstring says the small calibration draws "streams 3 to
  6 at their own indices". The code uses `TEST_ROLES`, every role on stream 1 (correct), so the docstring is stale.
  Also, `:172-173` draws stream-1 i = 500,000 + j, the same range as `TEST_ROLES`' `pilot_W1` base. Both are test
  uses, so it is harmless, but it breaks section 14's "i the test case". Move it to its own base.
- **m-6** (`extended/ts_screen.py:213`, `:233`). `declared_grid` and `check_count` read the declaration without
  checking its pin, unlike `seed_block`. `tests/test_declarations_fixed.py` covers the pin, so this is one line for
  defence in depth.
- **m-7** (`extended/ts_book.py:34-35`, `:113-114`). K3 is read as the rounded stop against k x T. At brackets of 20
  ticks or more that is almost never false, so K3 is near vacuous. The CHARTER's form is "the state's risk in whole
  micros" (allowance-capped), which a one-contract screen does not have. This is a defensible interpretation for the
  lead to record, not a defect.
- **m-8** (`ts_runner.py:477-481`). In staged mode every bracket of the ticket settings is booked for RL3's cutoff
  search, even where the staged rule then reads no row of them. Their outcomes are computed in memory and never
  written or used. State this in the staged manifest (for example "booked for the cutoff only: n").
- **m-9** (`extended/ts_sources.py:72-75`). `pdhl` and `vwap` take their first event at the 09:00 alert (the close of
  the bar stamped 08:59), while `sweep` starts at the bar stamped 09:00. Each matches its own section's words (6.1 and
  6.2 "alerts 09:00"; 6.3 "a bar trades beyond ... from 09:00"). Record it among the interpretations.

---

## Rulings on the worker's interpretations (the declaration silent)

1. **Settings, not setting-sessions, as the parallel unit:** accepted.
   - `Book.next_account` crosses sessions, and a ticket setting's cutoff search needs all its sessions.
   - Bytes are identical at 1 and 2 workers (`test_run1_is_byte_identical_at_one_and_two_workers`, and the
     calibration's own test). The run-1 one runs at the declared K lines with no picks, so it covers the rows but not
     a non-empty freeze. This costs only parallel granularity (62 units).
   - No grant crosses a process (`Grant.__reduce__` refuses). The workers' sources refuse 2022-01-03 on with no
     grant, and `_choice_check` runs in every unit.
2. **W2 and W3: one coin a week:** accepted.
   - With a coin a session, E[s_i s_j] = 0 inside a week, so the week drift adds no between-week covariance. The
     pilot's target share 0.5 would then be unreachable, and the bisection would refuse after 20 steps.
   - Section 17's argument for mutation (ii) ("a week's cluster sum five times its drift") needs the week's trades
     on one side. One coin a week is the only construction that meets the declared variance structure. The null
     holds because the side is independent of the drift.
   - Record it in the calibration's manifest, as with W2's calm volatility and W1's pilot tolerance of 0.3 +/- 0.05.
3. **The sweep's close-back window includes the sweep bar:** accepted.
   - "Within W minutes of that bar" admits the bar's own close. The close comes after the bar's extreme, and a
     wick-through bar that closes back inside is the canonical failed breakout.
   - The window is the closes of the bars stamped s .. s + W, where s is the sweep bar's stamp.
   - No look-ahead: the alert is the close-back bar's end.
4. **The VWAP band includes the just-closed bar:** accepted. This is the declaration's text: "over the anchor's bars
   stamped up to t - 1", where t is the alert. Both the close compared and the band are known at t.
5. **The staged fallback ranks only admitted rows, with no filling:** accepted.
   - Section 15 says "best four settings by section 9's rule", and section 9's rule ranks "among its variants
     passing K1 to K3".
   - A category with fewer admitted rows carries fewer. e_bar > 0 is the pick's test, not the ranking's.
   - `test_staged_fallback` shows the staged rows equal the full run's rows for the same variants
     (`assert_frame_equal`), the same stage A, and refusals for a dropped, an added or a mislabelled row.
6. **The two records-marker exemptions converted to `pytestmark = pytest.mark.records`:** accepted; this weakens no
   guard.
   - The marker only adds `tests/test_h3a_report.py` and `tests/test_studio_export.py` to the records tier. They still
     run in every fast tier (pyproject's records tier is a selection inside the fast tier's).
   - Their exemption lines were already void: the lever_space edit changed their digest, and `scripts/records_scan.py`
     says "the guard names the module again until it is marked or re-measured". Marking is the conservative branch.
   - `tests/test_records_marker.py` passes at 04e7ae6 (below).

---

## What I attacked and found nothing

- **Held-out and ranking-year leakage.**
  - `ts_reader.check_session` refuses any session from 2024-01-02 under any grant, and from 2022-01-03 without a live
    minted `ts_rank` grant. A `ts_choose` grant refuses after 2021-12-31.
  - `LedgerDoor.bars` confines `ts_choose` to 2020-01-02..2021-12-31 and `ts_rank` to 2021-11-01..2023-12-29,
    refuses an end from 2024-01-02, and refuses a source that returns days outside the span.
  - `ProductionStub` refuses every call. The CLI's `run1` and `run2` exit with its reason. `_prod_ceilings` and
    `_prod_context` raise `NotBuilt`.
  - Run 1 checks every day (`_choice_check`, `check_session`). Run 2 books only days from 2022-01-03
    (`check_trade_session`). The look-back days are never booked.
  - The `ts_choose` recompute is ledgered and finished before `rank`, and refused after it. The `rank` line is written
    before any ranking bar, so a crash spends the read. The once rule works by declaration and by category.
  - Grants cannot be forged (`_mint`, `replace` refuses) or pickled.
  - `_prod_rank_sessions` reads the day calendar only.
  - `measure` refuses dates outside the choice years and reads synthetic bars only.
- **Look-ahead in the sources (code read).**
  - `PDHLMarket`, `VWAPBand` and `Sweep` read `c[a]`, the bar stamped a - 1, at alert a. The VWAP centring reference
    `tp[argmax(pres)]` is at or before every index where the band is defined.
  - `Gap` reads the 08:30 mark (bars to 08:29), and its live slot comes from scheduled windows only.
  - `Ext` and `VSurge` read the library's marks at their alert. Re-arming reads marks at or before the alert.
  - `_admissible` reads only the calendar and scheduled windows.
  - The stop's T_s(d) comes from `s1_range.add_trailing` (earlier days only).
  - The book's `free_at` gates the next offer by an exit at least five minutes before its live slot. `_groups` sorts
    by live slot, so the two level loops cannot invert the order.
- **The statistic and rules.**
  - The clustered ratio SE (D/(D-1) form), SE = max(SE_s, SE_w), and G of the larger are checked against a hand
    computation.
  - LB uses Student's t on G - 1 at 1 - 0.025/4, and the normal mutation is separate.
  - The score is (e_bar - SE)/(1 + w), with ties by trades then section 6's order. The choice rule drops a category
    whose best-score pick has e_bar <= 0; it does not fall back to a positive second-best. The ranking requires K1 to
    K3 in each year and pooled e_bar > 0, then takes the first 4.
  - K2 counts window flattens (`window_flatten_trade` books kind FLATTEN).
  - r0 is -(entry ticks x tv + fee)/(S x tv), with no exit tick (`EXIT_TICKS[TARGET] = 0`) and no volatility.
    Mutation (iv) is +|r0| on every excess.
  - The week key is the ISO week of the trading date. The -1 mutation moves a Monday back a week.
- **The count.** 62 settings and 372 variants, id for id and in order, are checked against section 6.9's table parsed
  from the text. A dropped, added or swapped variant refuses, as do a non-exposed one and a planted miscount in the
  text. A mode-`full` result file must hold all 372 in order.
- **The calibration.**
  - Worlds, bracket, pilots (bisection, 20 steps, refusal), mu0 on stream 6 at i = c R_0 + j, replicates on streams
    3, 4 and 5, and the W2 pilot on stream 7 at i = s R_P + j.
  - The declared statistic and every mutation read off the same replicates and are centred by the same mu0. The mean
    check is uncentred.
  - The verdict requires the declared statistic to pass in W1 and W2 at both brackets, and every mutation to fail
    where it is read (r0-twice fails on either check). The CLI refuses R, R_0 or R_P other than 2,000, 2,000 and 200.
  - The positive control's LB is above 0 with a planted drift.
- **Identity.**
  - Five accounts, at most one trade each a session, rotation kept across sessions; one position at a time; the
    five-minute gap; at most five trades a session. An overlap re-check raises.
  - L = 5 is checked on every kept offer (`check_latency(o, REFERENCE_L)`), and `PDHLMarket(latency=4)` refuses.
  - Tickets and scheduled orders are latency-free, with the five-minute publish check. The closed window and news
    windows refuse and leave the level armed (tested).
  - Stops go through `survey_route.stop_on` with the caps. The walk is `triggers.JOURNEY` via `triggers.execute`.
  - No change under `vendor/`, `identity/`, `config/` or `results/`. The `lever_space` addition is a new `DECLARED`
    pair read only by `latency_cells`, and `T1` is unchanged.
- **Seeds.**
  - The block is read from section 14 of the pinned text, with its hash checked, and never typed.
  - Every key is `[block, stream, i]` of one length, and a stream not in 1..7 refuses.
  - The tests use stream 1 only, including the calibration's tests through `TEST_ROLES`. The measurement uses
    stream-1 indices 3000 and 3100 and up. No production stream is drawn by any test.

## Tests run (worktree at 04e7ae6, clean; `OMP_NUM_THREADS=1`, one process at a time, under `timeout`)

- `tests/test_ts_stats.py tests/test_ts_book.py tests/test_ts_sources.py`: 30 passed.
- `tests/test_ts_runner.py tests/test_ts_calibration.py`: 25 passed.
- `tests/test_records_marker.py tests/test_trigger_sides.py tests/test_lever_space.py`: 137 passed (the marker
  conversion holds the guard).
- The B-1 probe: `leak_probe.py` and `leak_probe2.py` in the session scratchpad (synthetic stream-1 series of the
  test module; no bar).

## What I could not check

- The calibration's verdict at R = 2,000, the pilots' convergence on the declared bounds (0 to 4 ticks a minute) and
  the mutations' rates. These belong to the lead's clean run. Section 17's arguments put mutations (ii) and (iii)
  about 2 to 3 Monte Carlo SDs above their band edges, so the record decides.
- The production providers that do not exist yet: k\*(w) on the reference design's choice-year walks, and the news
  windows. Q-294b must give each its own identity and look-ahead test. The reader change is out of scope here.
- The section-15 timings in the hand-back. I did not re-time them.

# Red-team review: `prereg/DRAFT_F-15_trigger_screen_w1.md` (wt/wt-features 553d34b), before the pin

Reviewer: red team (one review, E-326). Read: the draft in full; `prereg/F-14_trigger_screen.md` (a word diff
against the draft); `extended/walker.py`, `extended/ts_book.py`, `extended/triggers.py` (`JOURNEY`, `admit`,
`segments`, `rules_for`, `order_for`, `flatten_bar`, `window_flatten_trade`, `execute`), `extended/components.py`
(`_worse`), `extended/ts_screen.py`, `extended/ts_calibration.py`, `extended/ts_runner.py` (stage A, staged reads,
production providers), `extended/ts_freeze.py`, `extended/ts_stats.py`, `extended/ts_reader.py`,
`extended/ts_synthetic.py`, `scripts/ts_screen.py`, `extended/results.py` (`write_result`), `tests/test_ts_draft.py`,
`tests/test_ts_runner.py`; the lead's `records_e393.py`, `records_e395.py`, `records_e397.py`;
`results/ts_screen_calibration.csv` and its manifest (main tree); `ts_measure_5be1c24.json` and its log;
`ts_calib_chain.log`. The brief's framing (the convexity story, "attack the pair argument") was read as a list of
places to look, not as a conclusion; every claim below was checked against code or computed.

## Verdict: **must be re-declared** (BLOCK)

One blocking finding (B-1): the deciding statistic is the pooled e_bar, whose null mean on a real history is
**first order** in the market's net drift times a pick's side imbalance -- the same class of defect ("drift scored
as trigger edge") that E-395 (2) ruled material at w = 1.5 and 2, where it was only second order. The draft names it
(9 (f), 18 item 12) but leaves it beside, and its operator-facing section 0 states the opposite. The pair argument
itself (section 9 (a)-(e)) is **correct** against the walker's code, case by case; its two residuals are named
correctly; every recomputed count and figure is right. The minor findings change no declared rule.

This is F-15's first BLOCK cycle (E-326: a second goes to the operator; E-396: as the lead's recorded default, not a
blocking question).

---

## Blocking

### B-1 (blocking: math / false pass) -- the pooled e_bar decides, and its null mean is first order in drift x side imbalance

**Where.** Section 0, `prereg/DRAFT_F-15_trigger_screen_w1.md:174-178` ("At one to one that effect is exactly zero,
whatever the trend ... so a positive reading can only come from the trigger"); section 9 (b) `:689-700` (the null
stated as "a trade's side carries no information about the path after its entry"); 9 (f) `:739-746`; the choice rule
`:765-771` and the ranking rule `:776-780` (both on pooled e_bar); 18 item 12 `:1239-1243`; Changes item 3 `:59-67`.

**Evidence.** Section 9 (b) proves E[e] <= 0 under (i) a fair-coin side independent of the path, or (ii) a path law
symmetric under reflection with a side independent of the path. The screen reads **one history** (2020-2021 to choose,
2022-2023 to rank), so its relevant null is conditional on that history's realised drift, which is not symmetric
(the draft itself: "NQ fell through 2022 and rose through 2023"; 2020-2021 rose). A trigger's side is not a coin.
Under a constant drift mu with a side that is long with probability p **and carries no information about the path**
(the draft's own null), the long trades' mean gross is f(mu) > 0 and the shorts' f(-mu) = -f(mu) - (pair loss), so the
pooled mean is approximately (2p - 1) f(mu): **first order in mu**, whereas the w = 2 convexity premium that motivated
this family is f(m) + f(-m), second order in m. In R per favoured trade, f(mu)/S is about mu E[tau]/S, about
mu S / sigma^2 (ticks a minute, ticks a root-minute, stop in ticks): it **grows with the stop**, while the exit-cost
offset that keeps the calibration's means negative (x / S, about 0.04 R at the calibration's 20-tick stop) shrinks as
1/S. At NQ's stage A stops (a multiple of the trailing range, far wider than 20 ticks) the drift term can dominate the
offset. A hypothetical, labelled as such: mu = 0.05 ticks/min, sigma = 20 ticks/sqrt(min), S = 200, p = 0.7 gives
0.4 x 0.025 = 0.01 R, a quarter of the operator's size (0.04 R).

**Synthetic demonstration** (the reviewer's scratch check, exploratory, no result file; script in the appendix): the
calibration's own bars (`ts_calibration._bars`, S = 20, sigma 4 ticks/min), the screen's own book, walk, costs and r0
(`ts_book.book_day`), W1's eight market alerts, a constant drift mu for every session and a side drawn long with
probability p **independently of the path**, 10 replicates x 200 sessions each:

| mu (ticks/min) | p long | pooled e_bar (R) | e_bal (R) |
|---|---|---|---|
| 0.0 | 0.7 | -0.049 | -0.049 |
| 0.1 | 0.5 | -0.055 | -0.054 |
| 0.1 | 0.7 | +0.008 | -0.045 |
| 0.2 | 0.7 | +0.065 | -0.039 |

With an uninformative side the pooled e_bar's mean turns positive with drift x imbalance; e_bal stays at or below
zero, as 9 (f) says it should.

**Failure it allows.** A variant whose side leans long (follow, break, continue and extend sides lean with a trending
market: `pdhl` break, `gap` extend, `ext` continue, `vwap` continue, `sweep` follow, `p14` with_breakout) gains e_bar
on 2020-2021 from the bull drift alone and is preferred by the choice rule over a variant with real timing
information; on 2022-2023 a side whose imbalance tracks the year (short in 2022, long in 2023) passes "e_bar > 0
pooled" from the two years' drifts. The pick is then listed as a lead and enters the combined survey's declared inputs
(E-385 (1)) on a reading the draft itself calls "the market's net move, not the trigger's timing". Section 0 tells the
operator this cannot happen.

**Remedy** (a change to a declared rule, so a `_v2_` text and a full re-read). Either:
- **(A, recommended)** make the side-balanced mean decide: e_bal per year, averaged over the half's years (2020 and
  2021 for the choice; 2022 and 2023 for the ranking, with "e_bal > 0" in place of "e_bar > 0 pooled"), its SE by the
  clustered linearisation u_d = (E_L,d - e_L n_L,d) / (2 N_L) + (E_S,d - e_S n_S,d) / (2 N_S) per session and per ISO
  week, the larger deciding (the same max(SE_s, SE_w) rule); a per-side supply line (a minimum count of each side in
  each year, the lead's figure, pinned now) or a declared fallback when one side is thin; the score (e_bal - SE) / 2.
  Add one calibration world in which the change can fail: W4, a constant drift of one sign over the whole read with a
  path-independent side at p = 0.7 (sizes declared now), the declared statistic's mean and rate checks read there, and
  a fifth mutation "pooled e_bar in place of e_bal" that must fail W4's mean check (the table above shows it would).
  Stream, cell and count arithmetic follow (a W4 replicate stream and a fourth null-mean cell, or W4 read uncentred
  only). This is a statistic change, not a bracket change, so section 17a's build scope grows (ts_stats, ts_calibration,
  ts_freeze's recompute, ts_runner's result columns).
- **(B)** the lead rules on record that a trigger's side imbalance in a trending history counts as the trigger's
  reading (the side is computed from the path, so a long lean in a bull market is a time-series-momentum property), and
  section 0, 9 (b) and 9 (f) are corrected to say the deciding statistic scores drift x imbalance as edge, with e_bal per
  year printed beside every pick and every listed trigger. This keeps the known channel open; the red team does not
  recommend it, but it is a coherent ruling.

Either way section 0's sentence at `:177-178` must go.

---

## Minor

### m-1 (minor) -- residual 2 (the book's later trades) is "bounded" only net of the exit-cost offset; its sign checks out
`:719-730`, `:1097-1098`, `:1244-1247`. The W1 mean check reads the uncentred e, whose null mean at w = 1 sits below
zero by the exit-cost offset (F-14's record, `results/ts_screen_calibration.csv` row `mean,W1,declared,1.0`, against
that row's `band_hi`): a positive residual on the gross is detected only once it exceeds that offset, which at the
20-tick stop is about the operator's whole size. So the check bounds E[e] <= 0 in W1 (which is what validity needs),
not the residual. The reviewer's scratch check (appendix; the build's own book through four laws: W1 as built at
session-drift sd 1 tick/min, W1 at sd 3, a within-session reversal at 11:30, a drift flipping every 20 minutes;
25 x 200 sessions each, both coin sides walked on the same bars): the first-trade pair sum was never above zero in any
of the four laws (the pair argument holds on the code, sub-steps included); the long and short books' entries
differed in 4 to 9 % of sessions; the later trades' paired mean gross was negative in all four laws; a whole-book
pair sum above zero occurred in under 1.1 % of sessions (so the path-wise claim fails for the book, as the draft
concedes, while the mean stays below zero). Also, the text's "it moves a later trade's slot by the minutes between a
touch of S and a trade through of S + 1" (`:723-724`) understates it: after the other side's stop touch the open side
can wander the rest of the walk (or be stopped too); the shift is rare, not small. **Fix:** say "checked net of the
exit-cost offset"; report beside in the calibration record W1's mean gross g/S split into first and later trades (a
reporting change, deciding nothing). The side-symmetric busy rule of item 13 is not needed on this evidence.

### m-2 (minor) -- 9 (b) (i)'s scope: the pair needs a side-free entry; `limit` entries do not have one
`:681-684`, `:689-696`. The pair argument fixes "the fill bar and the fill price, the same for either side". That holds
for `market` and `scheduled`. For tickets the opposite side's order (`triggers.order_for`) fills on the same bar at a
price no better (resistance: buy stop at R + 2 ticks against a sell limit at R; support: buy limit at Sp against a sell
stop at Sp - 2 ticks), so the sum is still at most zero -- but the void rules differ when the price at live equals the
level (the limit is void, the stop is not). For `p14`'s `limit` entry the two sides' orders fill on different events
(a buy limit on a fall through P, a sell limit on a rise through P): no path-wise pair exists, and E[g] <= 0 rests on
adverse selection, plausible but unproved. Nothing decides on it (the calibration trades `market` only; real bars have
no coin). **Fix:** restrict (b) (i) to side-free entries, add the ticket extension and the `limit` caveat in one sentence
each; case 3's "the pair is ... the walker's mirror at `rule_fill`" is a hypothetical mirror, not the coin's other order.

### m-3 (minor) -- section 17a misses the calibration's output name: the F-15 calibration would refuse at its end
`scripts/ts_screen.py` writes `RES.write_result(rec.frame(), "ts_screen_calibration", ...)`; F-14's record
`results/ts_screen_calibration.csv` is being committed on master (E-394), and `extended/results.py` refuses to
overwrite ("a result file is never overwritten"). A clean checkout of the F-15 build carrying F-14's record would run
the full calibration (about three hours at two workers, `ts_calib_chain.log`) and then refuse at the write; the
tempting repair (moving F-14's file) would break "a failed check stays on record". `:1151-1181` says "no other code
change". **Fix:** 17a names the new result name (e.g. derived from `DECLARATION_ID`) for the calibration, and the
run 1, run 2 and freeze names likewise (no F-14 file exists for them, but tie them to the declaration).

### m-4 (minor) -- 17a reads as "runnable after these constants", but Q-294b's production pieces are still `NotBuilt`
`:1153-1155`. `ts_runner._prod_ceilings` (k\*(1) on the reference design's choice-year walks) and `_prod_context`
(the news windows) raise `NotBuilt`; `ts_reader`'s production door refuses until the purposes are added. Section 18
items 6 and 8 mention two of the three. **Fix:** 17a says Q-294b's items (reader purposes, news-window loader,
production k\*(1)) remain before run 1, and that `ts_screen` in item 3 means both `extended/ts_screen.py` and
`scripts/ts_screen.py`.

### m-5 (minor) -- section 15's "upper bound" holds for the synthetic measurement, not for the real run
`:963-966`. `ts_measure_5be1c24.json` timed 63 **synthetic** sessions with `ts_synthetic`'s stand-in ceilings
(0.9 x the k range's top), so the real run's stage A k\*(1) computation, the reader's I/O, the news loader and real
bars' offer density are not in it; "run 1's wall time ... is therefore at most `run1_projection_h`" is not an upper
bound on the real run, and "`run1_peak_mb` bounds its peak per process" (63 synthetic sessions) does not bound a
500-session real process -- the section's own earlier pointer (`results/f13_pilot_cost_r10.csv`'s `call,world`
`peak_mb`) is the better memory guide, and E-320 (4)'s worker count read from the synthetic peak could oversubscribe
memory. The pessimistic 17-hour bound (62 x 2 x 500 s) still clears E-333's 48 hours with room. **Fix:** call the
measurement a guide, keep the pessimistic bound as the gate, and set the worker count from a real-bar peak (the
first real setting's, or the f13 row). The calibration's projection is a true upper bound (synthetic both ways; F-14's
actual run came in under its projection).

### m-6 (minor) -- the pin-order list omits H4's as-traded P-14 reading
`:295-303`, `:1256-1257`. H4 (`prereg/H4_rebaseline.md:258`) reads P-14's registered side unreflected on the search
years (H4-A's as-traded reading), collected after F-14's pin (E-386 to E-393). `p14` is wholly exposed, so nothing
changes; the ledger should still list it beside Q-279 and Q-281. **Fix:** one clause in section 2's "Other reads" and
in item 17.

### m-7 (minor) -- the seed block's form
`:917-937`. `ts_screen._block_from` (`extended/ts_screen.py:135`) accepts only an **eight-digit** block
(`^\|\s*(\d{8})\s*\|\s*the screen's one block`); section 14 does not say so, and a nine- or ten-digit block would make
`seed_block` refuse. **Fix:** section 14 states the block is eight digits (or 17a changes the regex). The gatekeeper's
search should also exclude the reviewer's scratch keys of this review (`[424242017, k, j]`, k = 1 to 4 and 9, no
file kept outside this note) and the three-way seed module's blocks (`three_way_seeds.in_block`). Keys are all
`[block, stream, i]`, one length: no collapse.

### m-8 (minor) -- wording
`:1160` "the LF sha256 of its pinning row" should read "the LF sha256 of this file, as its pinning row carries it"
(that is what `check_pin` compares). Changes item 4 `:70-72` says both residuals are "bounded"; per m-1 the second is
checked net of the cost offset.

---

## The brief's named points, answered

- **The pair argument (9 (a)), case by case against the code.** Targets (`walker.walk`: `first(rmf, T, strict=True)`,
  a trade through of T + 1), stops (`first(rma, S, strict=False)`, a touch), stop first on a two-barrier bar
  (`ja <= js`), gross booked at exactly -S / +T (`np.select`), the flatten (`worst_less_two` over `FLATTEN_BARS`
  1328-1330, less `FLATTEN_SLIP_TICKS`), resting fills (`fav` of the fill bar set to -inf, `adv` kept), gaps (booked at
  the barrier), sub-steps (none reach the booking), OCO (`components._worse` takes the lower gross; the book stays busy
  to the later exit, which is residual 2's family), costs (`net_r - r0` = (g - exit ticks) / S exactly, the entry ticks
  and fee cancelling: `ts_book.r0` is `-cost_r(TARGET, ...)`), `JOURNEY` without a breakeven move. Every case holds as
  written. Case 2's "with the bar ending 15:08 present" is the right condition (any present flatten bar gives
  l - h - 4 for two flattens; a missing 1328 is residual 1). The touch-versus-trade-through asymmetry is what makes
  the both-stopped whipsaw (-2S) possible and keeps the coin's mean gross below zero; it is also residual 2's only
  source. A window flatten whose walk ends on its own (`flatten="close"`, no rebook) gives close moves that sum to zero:
  still at most zero. Early-close days are refused by `book_day` unless the calendar voids them.
- **The two residuals.** Residual 1 is described exactly (`window_flatten_trade`'s cap at the stop and uncapped
  favourable side; 15:09-15:10 unread only when 1328 is absent); it cannot occur in the worlds (no windows, opens at
  the previous close, bars to 15:20). On real bars it is also implausible: a window's flatten bar is the one stamped at
  the window's **first** minute, five minutes before the release, so a gap of more than S + 2 ticks there needs a
  pre-release jump across a barrier. Reported beside is enough (item 14). Residual 2: see m-1 -- acceptable; not a
  demonstrated false-pass risk, but the "bound" is weaker than the text says.
- **The counts.** Settings 62; variants 62 x 2 = 124; the third text's 20; k_cells 124; N_list 4 (bracket-free);
  0.025 / 4 = 0.00625; m = 124: z = 3.538, n_req = 11,988; m = 372: 3.818 and 13,572; the MDE and power table
  (488, 976, 2,440, 4,880 at m = 1, 4, 124) and 0.76 and 2.44 recomputed with scipy -- all equal to the draft; the
  calibration's 3 cells, 6,000 stream-6 indices, 6 pass-line reads and 4 mutation reads match `ts_calibration` with
  17a's constants; the staged fallback 62 + 8 x 4 = 94 (every category has at least four settings) and F-14's 222.
- **Section 15's use of the measurement.** See m-5.
- **The fresh seed block.** Right to refuse F-14's block (its streams 2-7 are drawn and its w = 1 lines are on record);
  see m-7 for the form.
- **Section 17a.** On the code, the bracket set flows from `WS`, `NULL_MEAN_CELLS`, `BRACKETS`, `MUTATIONS` and
  `declared_grid`'s multiplier; `ts_runner` (stage A ceilings, `k_key`, staged reads), `ts_freeze` (staged second
  stage), `ts_synthetic`, `ts_calibration.verdict` and `scripts/ts_screen.py`'s null-mean loop follow without an edit;
  `ts_stats`' score reads each variant's w. Missing: the result names (m-3); Q-294b's production items (m-4).
  `tests/test_ts_draft.py` reads F-14's file by its own path and imports no changed constant, so it can stay F-14's.
  Under B-1's remedy (A), 17a grows.
- **Open items 12-18.** 12: B-1. 13: keep as is, with m-1's fix. 14: keep (reported beside). 15: m-7. 16: 124 is right
  (F-14 read no bar); the combined survey's row restates it. 17: m-6. 18: agreed.
- **e_bal against e_bar.** Yes, e_bal (per year) should decide: B-1.

## What I tried that found nothing

- **Held-out and confirmation leakage:** no new read; the reader confinement (`ts_reader`), `HELDOUT_START`, run 2's
  look-back from 2021-11-01 and the once rule are F-14's, unchanged; nothing of 2024 on, nothing of 2026-07-17 on.
- **Look-ahead:** nothing new in F-15; the in-sample choice-block thresholds (x_q, v_q, terciles, cutoffs over all of
  2020-2021) are F-14's and labelled (section 12); the k values from bars before the alert; the shift-invariance tests
  carried.
- **Engine or rule identity drift:** the walker, triggers, book and sources are untouched by 17a; the target
  floor(1 x S + 1e-9) = S; the reference blobs `b42f27ee...` and `edc78302...` verified with `git rev-parse` at 553d34b
  and b115878.
- **Vendored tampering:** the branch's only change since b115878 is the draft file.
- **The carried text:** a word diff against F-14 shows only the listed changes.
- **Sub-steps (E-395 (4)):** nil at w = 1, confirmed by the scratch check (first-trade pair sums never above zero
  across four laws with four sub-steps a minute).
- **Mutation teeth at w = 1:** each named mutation fails in F-14's w = 1 lines; mutation (iii)'s expected rates
  (Student's t with 9 df read at the normal quantiles: about 0.067 and 0.0225 against edges 0.0626 and 0.0157) leave a
  chance of order 1-2 % that it passes on a fresh block and the build is refused -- a false fail, inherited, not a
  false pass.
- **Selection after the fact:** the bracket set was chosen after F-14's synthetic record, labelled in section 19; no
  market outcome was read; the new calibration re-draws a law whose w = 1 lines already passed, which section 19 could
  say in one sentence.

## What I could not check

- The real-bar size of B-1's term (it needs the choice years' RTH drift and minute variance and each variant's side
  shares; not read, by the pin-order rule's spirit). The lead can compute mu and sigma from the choice years without
  any trigger outcome.
- Q-294b's production pieces (not built).
- Whether Q-281's supply probe holds any per-side outcome (the draft leaves it to the pinning row).

## Appendix: the scratch checks (exploratory, reviewer's own, no result file; run from the worktree root)

The imbalance check behind B-1's table (`python imbalance_check.py <worktree> <mu> <p> 10`):

```python
import sys, math
import numpy as np
sys.path.insert(0, sys.argv[1])
from extended import ts_calibration as CAL, ts_book as TB, triggers as T, walker as W
S, FEE = 20, 0.378
mu, p, R, n = float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4]), 200
tot = {1: [0.0, 0], -1: [0.0, 0]}; ebar_reps = []; ebal_reps = []
for j in range(R):
    rg = np.random.default_rng([424242017, 9, j])
    sigma = np.full(n, CAL.SIGMA_CALM); drift = np.full(n, mu)
    o, h, l, c = CAL._bars(rg, sigma, drift)
    sides = np.where(rg.random(n) < p, 1, -1)
    dates = tuple(CAL.weekdays(n)); hist = T.History.from_arrays(dates, ["CAL"] * n, o, h, l, c)
    trig = CAL.CalMarks(CAL.W1_ALERTS); costs = CAL.costs_of(FEE); book = TB.Book()
    rep = {1: [0.0, 0], -1: [0.0, 0]}
    for i, d in enumerate(dates):
        s = int(sides[i])
        day = TB.book_day(trig, lambda o, s=s: s, hist, i, T.DayContext(i, d), w=1.0, costs=costs, book=book, stop=S)
        for t in day.trades:
            rep[s][0] += t["excess"]; rep[s][1] += 1
    for s in (1, -1):
        tot[s][0] += rep[s][0]; tot[s][1] += rep[s][1]
    ebar_reps.append((rep[1][0] + rep[-1][0]) / (rep[1][1] + rep[-1][1]))
    ebal_reps.append(0.5 * (rep[1][0] / rep[1][1] + rep[-1][0] / rep[-1][1]))
print(np.mean(ebar_reps), np.mean(ebal_reps))
```

The pair check behind m-1: for each world replicate (`CAL.make_world("W1", default_rng([424242017, k, j]),
drift_sd=..., n_sessions=200)`, k = 1, 2; and two custom laws on the same `_bars` construction with a per-minute drift
of +m to 11:30 then -m, k = 3, and a drift flipping sign every 20 minutes, k = 4; m ~ N(0, 3) a session), every
session is booked twice through `ts_book.book_day` at w = 1, S = 20, once with side +1 and once with side -1 on the
same bars; it reports the first trades' pair sum of `gross_ticks` (maximum and mean), the later trades' paired mean
gross, the sessions whose two books' fill slots differ, and the whole-book pair sums above zero. 25 replicates x 200
sessions per law; about 150 s in all.

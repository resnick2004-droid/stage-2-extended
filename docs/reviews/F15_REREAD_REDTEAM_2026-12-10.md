# Red-team re-read: `prereg/DRAFT_F-15_trigger_screen_w1.md` (wt/wt-features 1ba6178), review round 2 of 2

Reviewer: red team (full re-read, E-207 (2); E-326 round 2). Read in full: the draft at 1ba6178 (1,521 lines; the
working tree is the same text), the diff 553d34b..1ba6178, my round-1 note `F15_DRAFT_REDTEAM_2026-12-10.md` and the
challenger's `F15_CHALLENGER_2026-12-10.md`. Code read again where the text makes a claim about it:
`extended/ts_calibration.py` (worlds, `_bars`, `make_world`, `trades_of`, roles, streams), `extended/ts_runner.py`
(result names, production providers, refusals), `scripts/ts_screen.py` (`calibrate`, `main`). Blob ids re-verified at
1ba6178. The brief's framing (the lead's rulings, "check that e_bal's null mean is zero to first order") was read as a
list of places to look, not as a conclusion. No bar, no held-out file and no result body was read.

## Verdict: **PASS with minors** (stands with readings)

B-1 is answered: e_bal per year decides, with a per-year clustered linearisation, a per-side supply line, W4 and a
mutation that must fail. The null-mean claim holds to first order under drift with unequal side counts **for a side
that is independent of the path** (section 9 (b) (iii)), and W4 with mutation (v) catches the pooled reading. Every
round-1 minor and every challenger item is answered. Every count recomputes.

There are five new minor findings and no blocking one. The most important (n-1) is a drift channel that e_bal does
not remove and the text does not name. It is the market drift scored through a **difference in the two sides'
exposure** (holding time over stop), not through their counts. I label it minor, and the reason is given there, so
the lead can overrule the label knowing why it was chosen.

---

## The round-1 findings, each checked

| item | answered? | where (draft line numbers at 1ba6178) |
|---|---|---|
| **B-1** pooled e_bar decides; its null mean is first order in drift x imbalance | **answered** | e_bal per year decides choice, ranking and list: 111-120, 680, 683, 827-843, 871-878, 886-897, 984-995; the SE linearisation u_d with 1/abs(Y) and per-(side, year) centring: 855-870 (checked: it is the delta-method influence of e_bal); section 0's false sentence is gone, 219-226; per-side line in K1 at stage A and stage C: 681, 984-985, 993; W4 declared with sizes: 687, 1244-1252; mutation (v) in W4's mean check: 1288-1290; build items: 1373-1392; option (A) of my remedy taken in full |
| m-1 residual 2 "bounded" only net of the offset | answered | 75-77, 802-818, 1271-1276, 1479-1484. A wording residue remains at 792 (n-3) |
| m-2 the pair needs a side-free entry; `limit` has none | answered | 69-70, 755-757 (case 3 called a hypothetical mirror), 763-779 (tickets and `limit` one sentence each, stated unproved, outside the calibration) |
| m-3 the calibration's result name collides with F-14's | answered | 99, 1393-1396 (`ts15_screen_calibration`, `ts15_screen_run1/run2/freeze`), 1497-1499 |
| m-4 Q-294b's production pieces still `NotBuilt`; `ts_screen` means two files | answered | 1371, 1411-1414 (verified against `ts_runner._prod_ceilings` and `_prod_context`, which still raise `NotBuilt`) |
| m-5 the synthetic measurement is not an upper bound on the real run | answered | 93-95, 1101-1104, 1114-1119, 1127-1130 |
| m-6 H4's as-traded P-14 reading missing from the ledger | answered | 356-358, 363-365, 1494-1496 |
| m-7 eight-digit block; the search's exclusions | answered | 1066-1070, 1355-1358, 1488-1490 |
| m-8 the LF sha256 wording; "bounded" in change 4 | answered | 1355-1356, 75-77; residue at 792 (n-3) |

**The challenger's five "change before pin" items:**

| # | item | answered? | where |
|---|---|---|---|
| 1 | reword section 0's "a positive reading can only come from the trigger" | answered | 219-226. A smaller overclaim remains at 226 (n-1) |
| 2 | e_bal gate with a per-side floor | answered, and made stronger: e_bal decides instead of only gating (B-1) | as B-1 |
| 3 | `p14` and `rl3` list slots | answered | 121-124, 244-246, 684, 703-705, 886-891, 995-997, 1033-1035, 1340 (the list guard), 1376 |
| 4 | 17a's "no other code change" is false | answered | 96-100, 1345-1352, items 4-9 at 1373-1402 |
| 5 | the list ranks by supply among nulls; the redraw gives no credit | answered | 249-256, 716-720, 1048-1054 |

The challenger's notes 6, 7, 8, 9 and 10 are answered at 227-230 and 1055-1059; 835-838; 879-881; 931-936; and
802-818 with 1292-1313.

**The lead's rulings.** `p14` and RL3 are not ranked for list slots: applied (above). The `ts15_*` names: applied.
E-395 (3)'s "bracket set only" is widened, said at 96-100 and 1347-1350.

---

## New findings

No blocking finding.

### n-1 (minor: math reading; one sentence and one beside column) -- e_bal removes the drift through the sides' *counts*, not through their *exposure*; section 9 (f) does not name the second channel

**Where.** Section 0 at `:226`: "which a side lean riding the market's net move cannot lift". Section 9 (b) (iii) at
`:770-772`. Section 9 (f)'s "What it does not remove" at `:839-842`. Section 12 at `:1001-1022`.

**Evidence.** Under a drift mu (ticks a minute), a trade's expected gross in R is about s · mu · E[tau] / S, where s
is the side, tau the time held and S the stop. So the per-year null mean of e_bal is about

  (mu_y / 2) · ( E[tau / S | long] - E[tau / S | short] ) - (the exit-cost offset).

That term is zero when the two sides' **exposure per trade** (time held over stop) is the same. It is not zero when the
sides differ in post-entry volatility or in time to the flatten. Section 9 (b) (iii) is correct as written: a side
"independent of the path" has the same exposure on both sides. But real sides are often tied to the volatility state
(the leverage effect: down-breaks and down-surges come in faster markets), and nothing in e_bal removes that.

**Scratch check.** This is my own exploratory check, with no result file. Setup: the calibration's own `_bars`, book,
walk, costs and r0, W1's eight alerts, S = 20, a constant drift of +0.2 ticks a minute, and **no directional
information in the side**. Results:

- Side long in calm sessions and short in stressed ones (W1's regime): e_bal = **+0.0465 R** (+/- 0.0038, 20 x 500
  sessions). The pooled e_bar is +0.041.
- The same rule with each session's stop scaled with its sigma (40 ticks when stressed): e_bal = **+0.023 R**
  (+/- 0.004). With a fixed k the drift gain in R goes as mu / sigma, so vol-scaled stops do not remove the term.
- The same rule with the drift flipping sign between the two years: e_bal = -0.041. The term cancels across years
  with opposite drifts, leaving the offset.

**The failure it allows.** Consider a trigger whose side carries no directional information but whose long trades are
held longer per unit of stop than its short trades. It gets a positive e_bal in an up year and a negative one in a
down year. The choice years (2020 and 2021) both rose, so at stage B the term has the same sign in both years and
biases each category's pick toward such variants.

On 2022-2023 the term cancels when the exposure asymmetry has a fixed sign (down-moves always the faster side). It
does not cancel when the asymmetry follows the trend, that is when the with-trend side is always the calmer one, as
in a grinding trend with violent counter-moves. In that case the term is positive in both ranking years and can lift
a no-skill pick over "e_bal > 0".

My order-of-magnitude estimate for real NQ is an assumption, not a read: RTH drift 0.1-0.2 ticks a minute, sigma about
25 ticks per root-minute, S about 150 ticks, and a 10-30 % exposure asymmetry. That gives a term of a few thousandths
of an R per year, up to about 0.008 R in the worst case: up to about a fifth of the operator's 0.04 R, and a fraction
of the ranking years' SE (about 0.045 R at n_eff 488).

**Why minor and not blocking.**
1. The declared statement (b) (iii) is true.
2. Section 9 (f) already handles drift-correlated sides the way the lead ruled: named, and shown beside. This channel
   is one more of them, just not named.
3. Its expected size is a fraction of an SE on an exploratory list that is never credited.

A rule that removes it would change the deciding statistic. That would mean an exposure-adjusted excess beside or in
place of e: e_i - s_i · mu_y · tau_i / S_i, with mu_y the year's realised session drift from the bars. That would be a
third round, which under E-326 goes to the operator, and I do not recommend it on this evidence. If the lead's sizing
(below) shows a per-year term above a quarter of the size, the label should be raised.

**Remedy (no deciding rule changes).**
- Section 0 at `:226`: "which a lean in the **number** of long and short trades riding a year's net move cannot lift".
- Section 9 (f): add a third survivor. "A side whose trades are held longer, per unit of stop, than the other side's
  (a different post-entry volatility or time to the flatten) earns the year's drift in proportion to that difference.
  The beside column shows it."
- Section 12 and 17a item 5: per pick, per side and per year, report the mean minutes held, the mean minutes held over
  stop, and the year's session drift from the bars, so that (mu_y / 2)(tau/S long - tau/S short) can be read beside
  each e_bal_y.
- Optional, the lead's call: the same column in W1's calibration record.

**Sizing without a trigger outcome** (light, before the pin if the lead wants it): the choice years' RTH drift and
per-minute sigma per year, computed from the bars alone, together with stage A's k_1 and k_2 values. That gives the
term's scale mu_y · S / sigma_y^2 per unit of asymmetry. It reads no outcome of any trigger.

### n-2 (minor: check coverage) -- nothing in the calibration distinguishes per-year balancing from half-level balancing

**Where.** `:1244-1252` (W4 is constant over both years); `:1321-1324` (e_bal's own tests).

**Evidence.** W4's drift and lean are the same in 2020 and 2021. In W4, a build that balanced the sides over the whole
half rather than year by year gets the same value as the declared e_bal, so it passes every check. But the real case
the text names (`:831-832`, "NQ fell through 2022 and rose through 2023") is exactly where the two forms differ.

My scratch check, case A: drift +0.2 with long share 0.7 in 2020, and -0.2 with long share 0.3 in 2021 (20 x 500
sessions).

| reading | mean | +/- |
|---|---|---|
| pooled e_bar | +0.053 | 0.0045 |
| half-level balanced mean | +0.053 | 0.0046 |
| declared per-year e_bal | -0.053 | 0.0049 |

**The failure it allows.** A build error that computes e_bal over the half would pass the calibration. It would
re-open B-1's channel at the ranking for any trigger whose lean follows each year's trend. Of the declared checks,
only the hand-computed unit test (`:1321-1322`) could catch it, and only if its example's long share differs between
its two years.

**Remedy (minor).**
- Required: state in `:1321-1324` that the hand example's long share differs between its two years, so that the
  per-year and half-level forms differ, and that the "one side duplicated" test duplicates one side in **one** year.
- Better, the lead's choice before the pin, at no added cost: make W4's drift and lean flip at the year boundary
  (+0.2 and 0.7 in 2020; -0.2 and 0.3 in 2021), and add a mutation (vi), "e_bal balanced over the half", read by W4's
  mean check. Case A shows the declared e_bal passes, and both the pooled e_bar (v) and (vi) fail with a margin about
  40 times the mean check's threshold. Mutation reads would go from 5 to 6, at change 2 `:59-60`, `:1288-1290` and
  17a item 7.

### n-3 (minor: wording, residue of round-1 m-8)

`:792` still heads 9 (d) "**Two residuals, named and bounded.**" Residual 1 is reported beside (`:799-801`), and
residual 2 is "checked net of the exit-cost offset, not bounded" (`:810`). **Fix:** "Two residuals, named: the first
reported beside, the second checked net of the exit-cost offset."

Also: `:222` ("At one to one that trend-persistence effect is exactly zero") is right for the continuous derivation
(`:22-23`). On bars the pair argument gives "at or below zero", because of the touch-against-trade-through asymmetry.
Suggest "zero (at or below zero on bars, section 9)".

### n-4 (minor: build scope) -- the "calibration passed" refusal before run 1 is declared but not in the code, and the rename moves its target

**Where.** `:978` (stage 0: "the calibration of section 17 on record and passed; else nothing runs"); `:1143`
(refusal); `:1393-1396`; `:1411-1414`.

**Evidence.** Neither `ts_runner.py` nor `scripts/ts_screen.py` reads a calibration record before run 1. The run1
path in `scripts/ts_screen.py` only raises `ProductionStub.WHY`, and `grep` finds no calibration check in
`ts_runner`. The gate exists only in words. F-15 renames the record to `ts15_screen_calibration` while F-14's failed
record `ts_screen_calibration` stays on file, so a gate coded later against the old name would read the wrong record.
The F-14 name has `passed` false, so that particular slip would refuse, which is the safe direction. A gate never
coded would let run 1 start after a failed calibration, guarded only by process.

**Remedy.** Add one line to 17a's "Still before run 1": run 1 refuses unless
`results/ts15_screen_calibration.csv`'s manifest verifies, records `passed: true`, has `prereg_id` F-15, and carries
this file's seed block. Add a test with a planted failed record.

### n-5 (minor: reading) -- e_bal's linearised SE with few clusters on one side

With a week coin, a side held in only one week contributes **zero** to SE_w: its centred week sum is zero by
construction. The SE then falls back to SE_s. In W3 (10 weeks) this happens with probability of about 1 %. W3 is not
in the pass line, and it only makes mutation (iii) fail harder. With four (side, year) means estimated, the
G/(G-1) correction also understates the variance slightly: by about 3 % in W2, which is far inside the band.

On real bars the per-side K1 line (50 trades) limits this, and LB is beside only. But the ranking score
(e_bal - SE) / 2 favours a thin side's understated SE a little. **Fix (optional):** one sentence in section 9 saying
that the t degrees of freedom and the SE are approximate when one side's trades fall in few clusters, and report beside
each side's cluster count per year.

---

## Notes (not findings)

- **`p14` and `rl3` read in run 2.** Their picks are read and reported on 2022-2023 with "the place the rule would
  give them". If the combined survey's declaration (E-385 (2)) is not pinned before run 2, those rows are
  real-path, per-side, per-year readings available when it picks `p14`'s span or `rl3`'s kinds. This is search-year
  selection, the survey's to count, not held-out leakage. The survey's declaration should state its pin relative to
  F-15's run 2.
- **The pair argument and the e_bal null.** The scratch checks above add to round 1's: per-year e_bal stays below
  zero in every world where the side is independent of the path. That held for a constant drift with a 0.7 lean
  (round 1: -0.039) and for drifts and leans flipping by year (-0.053).

## Counts, recomputed

| quantity | value |
|---|---|
| settings | 4 + 24 + 8 + 8 + 6 + 4 + 4 + 4 = 62 |
| variants and k_cells | 62 x 2 = 124 (per category 8, 48, 16, 16, 12, 8, 8, 8) |
| exposed / confirmable | 124 / 0 |
| third text's confirmable sides | 10 x 2 = 20 |
| N_list | min(4, 6) = 4 |
| alpha | 0.025 / 4 = 0.00625 |
| z at 0.00625 | 2.498 |
| z at 0.025 / 124 | 3.538 |
| n_req at m = 1, 4, 124 | 4,906 / 6,970 / 11,988 |
| MDE row at 488 | 0.1268 / 0.1512 / 0.1983 R |
| power at m = 4 | 0.0533, 0.1060, 0.3009, 0.6166 |
| ratio of MDEs | 0.76 |
| 11,988 / 4,906 | < 2.5 |
| mutation rates (i) | 0.134 and 0.058 |
| mutation rates (ii) | 0.079 and 0.023 |
| staged fallback | 62 + 8 x 4 = 94 |
| calibration cells | 4 |
| replicates | 8,000 |
| null-mean cells and stream-6 indices | 3, 6,000 |
| streams | 8 |
| pass-line checks | 3 + 3 + 1 = 7 |
| mutation reads | 5 |
| run 1's pessimistic bound | 62 x 2 x 500 s = 17.2 h |

Every count agrees across change 2, sections 0, 7, 8, 10, 14, 15, 17 and 17a. `NULL_MEAN_CELLS` (three) and section
14's c = 0 to 2 agree. The W4 stream, 8, with keys `[block, 8, j]`, is one length with every other key: no
collapse.

## What I tried that found nothing

- **Held-out and confirmation leakage.**
  - The years, the reader confinement and the once rule are unchanged from F-14 (`:401-417`, `:1147-1190`).
  - Nothing from 2024-01-02 is read, and nothing from 2026-07-17.
  - The p14 `registered` span's 17:00 evening belongs to the next trading date, so the last ranking session
    (2023-12-29) holds no 2024 bar.
  - No new purpose is added and no held-out ledger line.
- **Look-ahead.**
  - e_bal's year is the session's trading date.
  - The per-side counts are trade counts from the book, not outcomes of direction.
  - The gap rebook reads the exit bar's open, which is an outcome booking after the alert and is beside only.
  - W4's side is drawn independently of its bars.
  - The shift-invariance guard is carried (`:532-535`).
- **Engine or rule identity drift.**
  - `extended/walker.py` is not edited (`:1381-1383`, `:1408`); the gap rebook is computed beside, from trade-level
    fields.
  - The blob ids `b42f27ee...` and `edc78302...` were re-verified at 1ba6178.
  - The branch changes only the draft since b115878 (`git diff --stat`).
- **Vendored tampering.** None. `vendor/` is untouched on the branch.
- **Seed collisions.**
  - The keys are `[block, stream, i]` at one length.
  - Stream 8 is new and used by W4 only. The stream-6 cells are re-indexed (c = 0 to 2) on a fresh block, so F-14's
    draws are not reused.
  - My scratch keys this round are `[424242017, 9, 1000 + ...]`, inside the exclusion the draft already names
    (`:1069`, k = 9). They are nine digits, so they cannot equal an eight-digit block.
- **Mutation teeth.**
  - (iv) lifts e_bal by about (fee + entry tick) / S, about 0.088 R at the calibration's fee, against an uncentred
    mean of about -0.05: it fails the mean check.
  - (v) at W4's sizes reads about +0.065 against a threshold of about 0.001.
  - (i) and (ii): the design-effect arguments carry to e_bal under a coin side, since each cluster is one side.
- **Exclusion of single-side replicates** (`:1214-1216`). Whether a replicate is excluded depends on the coin draws
  only, not on outcomes, so it adds no bias. It is negligible in W1, W2 and W4, and about 0.2 % in W3, which is
  outside the pass line.
- **mu0 centring for e_bal.** In W1 to W3 the reflection symmetry gives E[e_bar_L] = E[e_bar_S]. The trade-pooled mu0
  then centres e_bal up to a ratio bias of order 1 / D.
- **Selection after the fact.** Section 19 labels the statistic, W4's sizes, the per-side line, the categories and the
  gap flag as chosen after the reviews and the synthetic scratch check. No market outcome was read.

## What I could not check

- The real-bar size of n-1's term. It needs each pick's per-side holding times, which are outcomes; the scale part
  can be computed from the bars alone (n-1's sizing).
- The W4 e_bal mean at R = 2,000 (scratch: 10 to 20 replicates only).
- Q-294b's production pieces (not built).
- Whether Q-281's probe holds any per-side outcome (the pinning row's check).

## Appendix: the scratch checks (exploratory, reviewer's own, no result file)

Script `ebal_check3.py`, run from the worktree root with `python ebal_check3.py . <case> 20 500`, about 15 s a case.
Every world uses `CAL._bars`, `CAL.weekdays(500)` (2020-01-06 on, so two years), W1's eight alerts, the five-account
`ts_book.Book`, `book_day` at w = 1 and S = 20, and fee 0.378. Keys are `[424242017, 9, 1000 + offset + j]`.

| case | sigma | drift | side | stop | e_bar pooled | half-level balanced | **e_bal per year** |
|---|---|---|---|---|---|---|---|
| A | calm | +0.2 in 2020, -0.2 in 2021 | long w.p. 0.7 in 2020, 0.3 in 2021, independent of the path | 20 | +0.053 | +0.053 | **-0.053** |
| B | W1 regime | +0.2 | long if calm, short if stressed | 20 | +0.041 | +0.046 | **+0.047** |
| C | W1 regime | +0.2 | as B | 20 calm, 40 stressed | +0.024 | +0.023 | **+0.023** |
| E | W1 regime | +0.2 in 2020, -0.2 in 2021 | as B | 20 | -0.038 | -0.038 | **-0.041** |

Each mean has a Monte Carlo SE of 0.004 to 0.007.

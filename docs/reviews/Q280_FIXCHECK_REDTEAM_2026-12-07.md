# Q-280 red team, the fix check (cycle 3): `prereg/DRAFT_F-TS_trigger_screen.md` (wt/wt-features dcc6fc7)

## What I read

- The draft at `git show dcc6fc7:prereg/DRAFT_F-TS_trigger_screen.md`. Its LF sha256 is
  `4d827ea4081d0793c294d1d1da63de1ecb8bac548b2edf991c4228e0b973b86f`, as briefed (confirmed). I read it in full
  (829 lines).
- `tests/test_ts_draft.py` at dcc6fc7, LF sha256 `d352bc53b24c8947a7b95a0cf48a993e14893f5f712f76b0675d96cd13b77e7b`,
  and its diff against 2fc5b6f.
- The wt-features worktree is at dcc6fc7 (checked).
- The prior notes: `docs/reviews/Q280_REDTEAM_2026-12-07.md` and `docs/reviews/Q280_REREAD_REDTEAM_2026-12-07.md`.
  The lead's rulings: `DECISIONS.md` E-374 (2).
- Stage 2's vendored record, cited where used:
  - `DECISIONS.md` D-283, D-286, D-298, D-546 to D-551, D-553, D-555, D-578, D-580, D-588 and D-592;
  - `config/search_program.yaml` (S1's fifteen rules);
  - `config/fills.yaml` (the `assumed` profile).
- This repository at dcc6fc7:
  - `extended/walker.py` (`EXIT_TICKS`, `Costs`, `cost_r`, `net_r`);
  - `extended/resolution_range.py` (`reference_design`, `MAP_*`);
  - `extended/three_way_baseline.alert_sigma`;
  - `extended/h4_coin_source.SIGMA_LOOKBACK_BARS`;
  - `prereg/DRAFT_F-RL3_resting_levels.md` sections 2 and 9.

**What I did not read.** No bar, no result body and no outcome. I took no lock and ran nothing heavy. My only runs were
small synthetic simulations in a scratch folder (numpy and scipy, seconds each).

**The brief.** It was neutral: it asked for a check, not a conclusion. Two of my findings go beyond the lead's E-374
rulings. I say where, and why.

## Verdict: BLOCK (must be re-declared)

There are two blocking findings:
- **FB-1** (confirmation leakage). Applied consistently, the declared exposure rule also exposes the four settings the
  text keeps confirmable.
- **FB-2** (a calibration check that cannot fail). The new least-cost r0 puts a conservative offset into the
  calibration worlds that masks the rate check.

Both change declared rules (section 2, 6.9, 8 and 10; section 17).

Under E-326 this is the declaration's third BLOCK.
- FB-1 is not a slip of drafting. Applied consistently, the rule the lead ruled leaves the screen with **no fresh
  variant on 2022-2023 (m_conf = 0)**. That is a scope question for the lead and the operator, not a few sentences.
- FB-2 is a few sentences: centre the rate check.

RB-2 is fully answered, and so is every minor. RB-1 is answered as the lead ruled it, but its defect class recurs
(FB-1).

---

## Part 1. The re-read's findings against the third text

| finding | answered? | where | note |
|---|---|---|---|
| **RB-1**, exposure inconsistent | **as ruled, yes; in substance, no** | sections 2 (three grounds, ledger rows), 6.2-6.9, 8, 10, 18 item 2; `test_ts_draft.py` (`M_CONF = 3`) | `vsurge`, `ext`, `rl3:pdc:fade`, every `rl3` break, `sweep:on:follow` and `vwap:session:continue` are exposed. I recounted 312 exposed and 60 confirmable, in 3 categories, with m_conf at most 3. But the rule is still applied unevenly, now at the confirmable set itself: **FB-1** |
| **RB-2**, r0 read sigma | **yes** | section 9 (r0 = gross zero less the entry ticks, the fee at the stop and the least exit ticks; "no volatility, no time to the flatten and no walk"); section 7's row; `walk_net` beside with sigma pinned at 60 bars | Checked below: E[e] <= 0 under the null for every convention the walker books. The fix has a side effect on the calibration: **FB-2** |
| r-1, mutations | yes | section 17: (i) the whole deciding SE trade-level; (ii) -1 day; (iii) z for t in W3 at w = 1; (iv) costs charged twice, in W1, the rate and mean checks | (i) and (ii) now pass because of FB-2's offset |
| r-2, W3 | yes | section 17: W3 is a mutation-detection world; the pass line is in W1 and W2; the declared statistic's W3 rates are reported beside | -- |
| r-3, mean check one-sided | yes | section 17 | -- |
| r-4, freeze chain | yes | section 16 items 3, 4 (d), 4 (e) (every field recomputed from bars and from run 1's file; the manifest's sha256 pinned in the freeze row); section 17's planted two-file edit | -- |
| r-5, once rule per category | yes | section 16 (f); section 17's planted later declaration | -- |
| r-6, the pin-order wording | yes | section 2 ("A reading of a kind exposes that kind"; Q-279's pooled shares and in-memory walks named as readings of `p14` and `pd`) | -- |
| r-7, ledger accuracy | yes, as listed | section 2: `vsurge`'s row, FV1-FV3, ORB6's `overnight_with`, `p14`'s repository reads; the open-reversion window 2009-06-01 to 2014-05-27 in both places | The ledger still omits S1's `glbx` and `pday` rules (part of FB-1) |
| r-8, unlabelled build choices | yes, with a residual | section 5 (the reference design `resolution_range.reference_design`, `MAP_SOURCE` `p14` / `market` / 5; the `assumed` profile); section 7 (sigma 60 bars) | "as at this text's base commit" names no commit: f-1 |
| r-9, streams | yes | section 14: stream 1 build tests, 2 W1's pilot, 3-5 the replicates; no `[seed, stream]` role | FB-2's remedy needs one more stream, declared now |
| r-10, plain words and constants | yes | section 0 ("312 of the 372", "Three categories", "at most three"); the test's `M_CONF`, `M_CONF_WORD` and phrases | The plain words' "made look worse" falls with FB-1 (f-3) |

### The exposure count, recomputed

- `vwap`: anchor `day` gives 12 settings, 72 variants. `session:continue` gives 6 settings, 36 variants. That is 108
  exposed; `session:revert` leaves 36 confirmable.
- `sweep`: `pd` gives 24; `on:follow` gives 12. That is 36 exposed; `on:fade` leaves 12 confirmable.
- `rl3`: three `break` kinds give 18; `pdc:fade` gives 6. That is 24 exposed; `on:fade` and `rn100:fade` leave 12
  confirmable.
- `pdhl`, `p14`, `gap`, `ext` and `vsurge` are wholly exposed: 24 + 48 + 24 + 24 + 24.
- Totals: 312 exposed and 60 confirmable, out of 372, with m_conf at most 3. The text agrees with this count. FB-1 is
  about whether the 60 are fresh.

### RB-2 checked: E[e] <= 0 under the null

The costs, from `extended/walker.py`:
- `cost_r` = (entry ticks x tv + fee + exit ticks x tv) / (S x tv);
- `EXIT_TICKS`: stop 1, target 0, flatten 2, ambiguous 1;
- `Costs.entry_ticks`: 1 on `market`, 0 on a resting order (a stop entry's slippage is in its price);
- r and r0 share one fee (`fee_by_stop` at the same S).

So r0 = -(entry ticks x tv + fee) / (S x tv), the least cost any exit of the trade can carry.

The gross side, convention by convention. Under a driftless path, each one books the trade at or below the
martingale value at a stopping time:
- the stop is read first on a tie;
- a resting fill's bar counts a stop and not a target;
- a gapped stop fills at the open;
- a limit fills only on a trade-through, so it is a tick adverse at the fill;
- the 15:10 flatten is at or below c(15:08) less two ticks;
- the window flatten is at or below the window bar's open;
- the book's skips are optional sampling on the past.

So E[r] <= r0 and E[e] <= 0 whatever sigma is. This holds for the `market`, `limit`, `ticket` and `scheduled`
entries alike. `walk_net` beside reads sigma from bars whose end is at or before the alert (`alert_sigma`), so it has
no look-ahead. It decides nothing.

### Section 10 recomputed independently

I used `statistics.NormalDist`, z_0.80 = 0.8416.

- **z.** 1.960, 2.394 and 3.818 at m = 1, 3 and 372.
- **n_req at m = 3.** 6,543.2, 6,281.5 and 5,816.2 at w = 1, 1.5 and 2; rounded up, these are 6,544, 6,282 and 5,817.
  At m = 1 they round up to 4,906, 4,710 and 4,361; at m = 372 to 13,572, 13,029 and 12,064.
- **MDE at m = 3.** 0.1465, 0.1036, 0.0655 and 0.0463 R at n_eff = 488, 976, 2,440 and 4,880.
- **Power at the size, m = 3.** 0.0655, 0.1262, 0.3379 and 0.6555.
- **Section 18 (d).** 2.32, 5.18, 1.34 and 2.99 points, printed as 2.3, 5.2, 1.3 and 3.0.
- **Section 0.** "about 6,500" and "three to seven points" both match.

Every figure matches the text.

---

## Part 2. Blocking findings

### FB-1 (blocking: confirmation leakage). By the declared rule, applied as it was applied to `ext` and `gap`, the four confirmable settings are exposed, and ground 3's premise is contradicted on the years that confirm

**The text.**
- Section 2, ground 1: "a reading of directional outcomes on data covering 2022-01-03 to 2023-12-29 exists for a side
  **equal or very close** to the variant's own side, **at any moment and whatever filter** the variant adds ... both
  sides of a feature so read are exposed -- unless ground 3's exception applies."
- Ground 3: "the opposite side of a ground-2 variant ... stays confirmable **where nothing else exposes it**, and so
  does a side whose **only prior reading found the effect running against it**. A seen effect in the other direction
  biases that side's 2022-2023 reading **down** ... Exposure guards against a reading that could have made a side look
  good on the years that confirm it."
- The rule opens: "each taken on its safe side wherever its reach is in doubt".
- `ext`'s row: "`ext`'s side, sign(c - MA60), is very close to the 60-minute momentum and range-position sides, and no
  reading found either running against one side | 1 (the safe reading) | all 24".
- The totals line: "The confirmable set is the mirror sides of ground 3: `vwap`'s session-anchored `revert`, `sweep`'s
  `fade` at `on`, and `rl3`'s `fade` at `on` and at `rn100`."

**Evidence 1. Ground 1 reaches the confirmable set through S1, a reading the ledger omits.**

S1 (D-578 (3), read D-580; `vendor/stage2/config/search_program.yaml`) read fifteen sides at P-16's all-day offer
marks on NQ 2020-01-01 to 2026-07-16, follow and fade as one two-sided test. Among them:
- `glbx`: c[t] - the open of the 17:00 CT bar;
- `mom30`, `mom60`, `mom120`;
- `rng15`, `rng60`;
- `lbrk5`, `lbrk15`.

The draft's ledger names "momentum over 1 to 120 minutes and the position in the last 15 and 60 bars' range". It never
names `glbx` or `pday`.

Setting by setting:

- **`rl3:on:fade` and `sweep:on:fade` (24 variants).**
  - The overnight high is the highest price of the bars stamped 17:00-08:29, so it is at or above the 17:00 open.
  - The fade sells when price trades through the overnight high (or, for the sweep, closes back just inside it), and
    buys at the overnight low.
  - At that moment c >= the 17:00 open (or c <= it at the low) on all but a rare edge, where the bar before the fill
    closes below a 17:00 open that sits at the overnight high.
  - So the fade's side is **minus `glbx`'s side, evaluated at its own moment**: "equal", by ground 1's "at any moment".
  - This is the `gap` precedent exactly. S3 read a side function at P-16's marks; the category trades the same function
    at its own moment with a filter.
- **`rl3:rn100:fade` (6).**
  - Its side at the fill is -sign(c - P_ref), with P_ref the close of the bar stamped 08:29. That is the fade of
    momentum since 08:29.
  - For a fill at 09:29 it equals the fade of `mom60` exactly, and at 10:29 of `mom120`. Between those times it is
    very close to `mom30`, `mom60`, `mom120` and `rng60`.
  - That is the same closeness the `ext` row calls exposure.
- **`vwap:session:revert` (36).**
  - Its side is -sign(c - VWAP_session), the mean anchored at 08:30.
  - At an alert near 09:30 it is ext's own side up to the weights: a volume-weighted mean of 08:30-09:29 against a
    plain mean of the same 60 closes. Later in the morning it is the fade of the `mom60` and `mom120` sides.
  - The text exposes `ext` as "very close" to S1. `vwap:session:revert` is at least as close.

**Ground 3 cannot rescue them by its own words.**
- Its first clause needs "nothing else exposes it", and ground 1 through S1 does.
- Its second clause needs the side's "only prior reading" to have found the effect running against it. S1's `glbx`,
  `mom30`/`mom60`/`mom120` and `rng60` found nothing either way: of the fifteen rules only `mom15` and `lbrk5`
  survived (D-580 (1)).
- That is the very wording the `ext` row uses to expose `ext`.

**Evidence 2. Ground 3's premise is contradicted on the span that holds the confirmation years.**
- The premise, carried from RL3 ("the known follow effect works against a fade pass", RL3 section 9), was written for
  RL3's judged block, 2024-2026.
- Stage 2's own split says the follow effect belongs to those late years:
  - D-580 (5): "on the early span alone both [`mom15_follow`, `lbrk5_follow`] are below P-16, on the late span both
    well above: the gain is the late years'".
  - D-580 (6): "in 2020-2023 it costs growth".
  - D-588: S3's follow candidate was "on 2020-2023 only slightly above".
- P-16 is the coin on the same schedule, so a follow side that grows less than the coin on 2020-2023 means a fade side
  that did at least as well as the coin there. By ground 1's own convention, a two-sided reading of one side is a
  reading of the other.
- So the reading of 2020-2023 most relevant to these fades did **not** find the effect running against them. If
  anything, it ran their way.
- That is "a reading that could have made a side look good on the years that confirm it", the text's own definition of
  what exposure guards against.
- At an overnight extreme or a round number reached from P_ref, the fade's side is also very close to the fade of
  `lbrk5` and `mom15`: the latest five-minute breakout and the 15-minute move point toward the level.

**Why this goes beyond the lead's ruling.**
- E-374 (2) ruled "`sweep:on:fade` confirmable" on the re-read's argument that a seen follow effect biases a fade
  down. Neither that note nor the ruling weighed S1's `glbx` rule or D-580 (5)'s span split.
- I raise this because the rule the lead adopted, applied to the record as it stands, reaches the other way. I am not
  re-arguing the lead's standard.

**The failure it allows.**
- `rl3:on:fade` (or `sweep:on:fade`, `rl3:rn100:fade`, `vwap:session:revert`) is chosen on 2020-2021 and read on
  2022-2023, where its LB clears 0.025 / m_conf.
- It is credited as a fresh confirmation, takes a forward slot, and its LB becomes the most a later declaration may
  credit as edge (section 13).
- Yet Stage 2 had already read its side (minus `glbx`), two-sided, on 2020-2026. It had also recorded that on
  2020-2023 the follow side of the nearest surviving rules did worse than the coin, which is the era pattern a fade
  would ride on 2022-2023.
- The "hold" is then partly a re-read, and the era is the one D-578's span guard exists to refuse: the follow effect
  lives in 2024-2026, the held-out years. A fade "confirmed" here is the hindsight the program declared against.
- With m_conf at most 3, there is no Bonferroni slack to absorb it.

**Remedy (a rule change; the lead's and, for scope, the operator's).** Any of these:

1. **Expose the four settings** (60 variants). Then m_conf = 0 and the screen confirms nothing on 2022-2023.
   - It becomes a choice-years reading, with every pick a lead for unread data, which is D-592's own conclusion for
     this window.
   - Sections 0, 2, 6.9, 8, 10, 13, 18 and the test follow from this.
2. **Declare an outcome-free closeness criterion now and apply it to all 372 variants.**
   - Measure, for each variant's admitted offers on 2020-2021 bars, with no outcome read, the share whose side equals
     (or opposes) each S1, S3 and A4 rule's side at the same moment, with a threshold pinned before the measurement.
   - Ground 3 then applies only where the reading **on a span containing 2022-2023** ran against the side. D-580 (5)
     shows that does not hold for the S1 survivors.
   - I expect this to expose at least the two `on` fades (agreement with `glbx` near 100 %), and probably all four.
3. **Confirm on years no Stage 2 side rule read** (section 18 (d): pre-2020 NQ, which S1, S3 and A4 did not read).
   - That is a data item, and possibly a purchase, so it is the operator's.
   - The fair-value readings that did cover those years (FV2, FV3) found reversions losing, which ground 3 can
     legitimately cite there.

In every case, add S1's `glbx` and `pday` (and S2's side-free state cells, as no exposure) to the ledger, and correct
section 0's "the fades and reversions that the earlier work, if anything, made look worse".

### FB-2 (blocking: a calibration check that cannot fail). The least-cost r0 builds a conservative offset into W1 and W2's 20-tick bracket that hides the very errors the rate check and two named mutations exist to catch

**The text.** Section 17:
- "a stop of 20 ticks, its target at w = 1 and, separately, at w = 2 ..., with Stage 2's MNQ costs at that stop ...,
  so a tick of cost is a material share of an R";
- "The pass line, for the declared statistic in W1 and W2 ...: the one-sided rejection rate of LB > 0 ... at most the
  upper edge of its binomial 99 % band";
- "Named mutations must each fail it": (i) the unclustered SE "in W1, the rate check"; (ii) the week key shifted by
  -1 day "in W2 at w = 1, the rate check";
- "A mutation that passes means the calibration has no teeth and the build is not accepted."

Section 9: r0 charges "the least of its exits' exit ticks (`walker.EXIT_TICKS`: the target's, none)".

**Evidence.**
- Under the null, E[e] = -(the expected exit ticks above the least) - (the adverse conventions).
- A stop exit pays `STOP_EXIT_TICKS` = 1 tick that r0 does not. At a 20-tick stop that is 0.05 R, and about half the
  trades stop at w = 1, two thirds at w = 2. So the offset is **at least about 0.025 R at w = 1** and about 0.033 R at
  w = 2, before flattens and ties.
- The text calls this a cost to power. In the calibration it is a cost to the check.
- My synthetic check, binary outcomes at w = 1, R = 2,000, the declared statistic (max(SE_s, SE_w), Student's t on the
  larger SE's clusters):
  - **W1-like** (500 sessions x 5 trades, within-session correlation 0.3):
    - with no offset: the declared statistic at 0.0475 / 0.0105; mutation (i) at 0.132 / 0.0525, failing as meant;
    - **with a 0.025 R offset: the declared statistic at 0.003 / 0.000; mutation (i) at 0.017 / 0.004.**
  - **W2-like** (104 weeks x 5 sessions, one trade a session, the week carrying half the variance):
    - with no offset: the declared statistic at 0.057 / 0.0105; mutation (ii) at 0.0805 / 0.0245, failing;
    - **with 0.025 R: the declared statistic at 0.0235 / 0.0065; mutation (ii) at 0.037 / 0.011.**
  - The band's upper edges are 0.0626 / 0.0157.
- So with the declared r0 and bracket:
  - mutations (i) and (ii) **pass**;
  - the declared statistic's own rate check cannot fail for an SE understated by up to about 2x in W1 (about 1.4x in
    W2). At the real brackets' stops the offset is about a tenth of an SE, so an SE error of that size would roughly
    double the real false-pass rate.

**The failure it allows.**
- As written, the build is refused with near certainty: two named mutations pass, so the declared screen cannot run.
  That is a stall, and it would be met only after the pin, forcing a new family.
- If the offset happens to be smaller in a world than I estimate, the declared statistic's rate check still has no
  power against an anti-conservative SE. That is the check whose job is to bound the false-pass rate of the deciding
  bound.
- E-207 lists "a check that cannot fail" as blocking. I label it so on that ground, while stating plainly that its
  likeliest outcome is a refusal, not a false pass.

**Remedy (a rule change in section 17, a few sentences).**
- Read the rate check (and the mutations' rate checks) on the **centred** excess, e_i - mu0, with mu0 the world's null
  mean of e.
  - Estimate mu0 per world and bracket on a pilot of its own stream (declare stream 6 now; R stated, at least 2,000
    sessions' worth), never from the replicates checked.
  - Alternatively, compute mu0 exactly: in a synthetic world each exit's share is known.
- Keep the one-sided mean check on the uncentred e, so r0's direction is still checked (mutation (iv)).
- Report the uncentred rates beside, as the real-data reading.

---

## Minor findings

- **f-1 (minor; r-8's residual).** Section 5 pins the reference design "at the base `scripts/f13_resolution_map.py`
  builds, both as at this text's base commit". The commit is not named. Name it, or the git blob ids of
  `extended/resolution_range.py` and `scripts/f13_resolution_map.py`, so the pin fixes it.
- **f-2 (minor; power only).** Section 10's n_req, MDE and power assume E[e] = 0 under the null. With the least-cost
  r0, e is understated by the expected extra exit cost: about 0.01 R at a 50-tick stop at w = 1, against the
  operator's size of 0.04 R. State the figures as upper bounds, or show them net of that offset at the stage A stop
  range. No validity change.
- **f-3 (minor; follows FB-1).** Section 0's "the fades and reversions that the earlier work, if anything, made look
  worse" is not what D-580 (5) records for 2020-2023.
- **f-4 (minor; wording).** Section 16 (e) has run 2 (purpose `ts_confirm`) recompute the stage A fields "under
  `ts_choose`". State that the recomputation is a separate `ts_choose` read, ledgered, inside run 2 and before any
  confirmation-year bar, or give run 2 that grant explicitly.

## What I tried that found nothing

- **The counts.** 62 settings, 372 variants, 312 / 60 and three categories. Section 6.9's column matches section 2's
  rows. The test's planted-miscount checks bite at the new constants.
- **RB-2's conservativeness**, convention by convention against `walker.py` (above). Also the `limit`, `ticket` and
  `scheduled` entries' entry ticks, and the fee shared by r and r0.
- **Section 10 and section 18 (d)**, recomputed independently (above).
- **Look-ahead.** Nothing new reads past the alert:
  - `walk_net`'s sigma (`alert_sigma`, bar ends at or before the alert);
  - the pinned reference design (choice years, direction-free resolution shares);
  - section 16 (e)'s recomputation (choice-year bars only).
- **Held-out leakage.** Nothing from 2024-01-02 is read. There is no `Judged-block reads:` line. The reader purposes
  and refusals are unchanged from the second text, and they held there.
- **Seeds.** One block, two roles, five named streams of one key length; no `[seed, stream]` role; no seed literal.
- **Vendored files and engine identity.** The 2fc5b6f..dcc6fc7 diff touches nothing under `vendor/`. The walk is
  `triggers.JOURNEY`. The cited functions and constants exist at dcc6fc7: `resolution_range.reference_design` and
  `MAP_SOURCE`/`MAP_ENTRY`/`MAP_LATENCY` (`p14`, `market`, 5), `three_way_baseline.alert_sigma`,
  `h4_coin_source.SIGMA_LOOKBACK_BARS` (60), and `walker.EXIT_TICKS` and `Costs`.
- **Mutation (iv)** (r0 charging the costs twice). It lifts e by the fee plus the entry tick, about 0.17 R at a
  20-tick MNQ stop, so it fails both checks under any offset.

## What I could not check

- **How far FB-1's overlap reaches, in numbers.**
  - **What:** on 2020-2021 bars only, with no outcome, for each confirmable setting's admitted offers, the share whose
    side equals S1's `glbx`, `mom15`, `mom30`, `mom60`, `mom120`, `rng60` and `lbrk5` sides (and S3's `lnbar1x4`) at
    the same minute.
  - **Cost:** light, one process, under the lock, minutes.
  - The finding does not depend on it for the `on` fades, whose side is minus `glbx`'s by construction.
- **The exact offset in W1 and W2.** My simulation is an idealised binary model with the stop's extra tick only. The
  build's worlds add the flatten and tie conventions, which enlarge it. The remedy does not depend on its size.
- **Whether any per-span, per-trade figure of S1's stage 1 exists.** I read only the decision rows, not
  `s1_sided_coin.csv`, which spans the held-out years.

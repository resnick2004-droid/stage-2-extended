# Q-280 red team, the re-read: `prereg/DRAFT_F-TS_trigger_screen.md` (wt/wt-features 2fc5b6f)

## What I read

**The target.**
- The draft at `git show 2fc5b6f:prereg/DRAFT_F-TS_trigger_screen.md`, LF sha256
  `619ab6a91e69c8ac12b34ec6472e8f443ee3734525fd754675b8ed999bca5c4f`, read in full (757 lines).
- `tests/test_ts_draft.py` at the same commit, LF sha256
  `fccf9555d26bc55b796f262e879ecb825ec3fae7a7f42e45a2c77da28b4ce17a`.

**What I read it against.**
- The first note, `Q280_REDTEAM_2026-12-07.md`.
- On master 81cd62a:
  - `DECISIONS.md`: E-007, E-022, E-036, E-223 and E-372.
  - The `extended/` modules: `triggers.py` (`rules_for`, `window_flatten_trade`, `RL3Tickets`, `JOURNEY`),
    `three_way_redraw.py` (`walk_net`, R-10's text), `reader.py` (rules 1 to 5), `resolution_range.py`,
    `s1_range.py` and `features.py` (the `gap` and `ret_*` rows). I also checked that every function the draft
    cites exists.
  - `prereg/DRAFT_F-RL3_resting_levels.md` sections 2 and 9, and `prereg/DRAFT_F-02_resting_levels.md` (its G1).
- Q-279:
  - its brief and its red team (`Q279_REDTEAM_2026-12-07.md`);
  - `wt/wt-fs1`'s F-13 text 3, but only where it names `rl3`.
- Stage 2's vendored `DECISIONS.md`, spot-checked:
  - D-105 to D-112, D-124 and D-125, D-126 and D-128, D-193 and D-202;
  - D-249, D-250, D-252, D-264, D-276 to D-281, D-283, D-286 and D-298;
  - D-460, D-469, D-550, D-553, D-555, D-578, D-580, D-586, D-588 and D-592.
- Stage 2's configs: `config/open_reversion_nq.yaml`, `config/orb6_grid.yaml`, `config/orb3_search.yaml`,
  `config/orb5_grid.yaml`.

**What I did not read.** No bar, no outcome and no result body. I opened no walk log and no resolution map.

**Scope.** As briefed: the five blocking classes. Everything else is a minor note.

## Verdict: BLOCK (must be re-declared)

There are two blocking findings. Each changes a declared rule:
- **RB-1** changes the exposed set fixed at the pin.
- **RB-2** changes how r0 charges a forced exit.

The first note's three blocking findings are answered in form. Section 10's arithmetic is right at m = 1, 5 and 372.
Section 18 (d)'s figures are right as well.

**This is cycle 2 of E-326's count on this declaration.** Under E-326 it now goes to the operator with a plain
summary:
- RB-1 is a real integrity defect: the exposure rule is applied inconsistently, so some confirmations would not be
  on fresh data.
- RB-2 is a real math defect, small and bounded: the zero-edge value can overcharge a forced exit, and the check that
  is meant to catch this cannot see it.

Both fixes are a few sentences each. Neither is scope growth.

---

## Part 1. The first note's findings against the new text

| finding | answered? | where | residual |
|---|---|---|---|
| B-1, exposure | **in form, yes**: variant-level rule; an exposed variant never holds, never takes a slot and has no creditable bound; the ledger is widened; the pin-order condition is added | sections 2, 9, 11, 13 | the rule is applied inconsistently across categories: **RB-1**. The ledger has gaps: r-7 |
| B-2, calibration | **in design, yes**: worlds W1 to W3, R = 2,000, a one-sided pass line, four named mutations, Student's t on the winning SE's clusters | sections 9, 17 | three of the mutations are under-specified and one is the wrong way round (r-1); the declared statistic can fail W3 for a correct build (r-2); the mean check is two-sided (r-3); r0's main real-data offset is outside every world (**RB-2**) |
| B-3, the freeze and the once rule | **yes**: `ts_confirm` is ledgered and once only, and a crash spends it; checks (d) and (e); the sources refuse 2022+ before the freeze row; planted-defect tests | sections 16, 17 | (e) recomputes ids but not thresholds, and the manifest is unpinned (r-4); the once rule is per declaration, not per mechanism (r-5) |
| m-1, the brackets' sources | yes | sections 2, 4, 5 | the "reference design" whose walks set k\*(w) is unnamed (r-8) |
| m-2, the count's origin | yes | section 8 | -- |
| m-3, ext's bars | yes | section 6.7 | -- |
| m-4, 07:35 wording | yes | sections 3, 5 | -- |
| m-5, r0's inputs | **partly**: L = l, the module path and the conventions are named | section 9 | sigma's lookback is still unpinned. The new x_flat ("the expected worst price ... at sigma") makes r0 depend on sigma: **RB-2** |
| m-6, releases, origin, MNQ | yes: every calendar held plus a declared data item; the flatten's origin named (E-223 M-4, ours); MNQ treated as under the window (the conservative reading) | section 5, 18 items 5 and 6 | -- |
| m-7, per side and per year | yes | section 12 | -- |
| m-8, in-sample | yes | sections 9, 12 | -- |
| m-9, look-back | yes (from 2021-11-01, normalisers only) | sections 4, 16 | -- |
| m-10, more years | yes; I recomputed the figures (below) | section 18 (d) | the open-reversion window is stated two ways (r-7) |
| m-11, orb's refused break | moot: orb is out (D-281, D-277, E-007 (b)) | section 2 | -- |
| m-12, `limit_window_min` | yes (30) | sections 5, 7 | -- |

**A correction to the first note.**
- The first note said that skew makes the normal bound anti-conservative at w = 2, citing an Edgeworth figure. That
  figure belongs to the **non-studentised** mean.
- For the studentised statistic the draft now uses, the one-term Edgeworth term is
  -(gamma / 6)(2x^2 + 1) phi(x) / sqrt(n) on the upper tail. Positive skew (w > 1) therefore **thins** the upper
  tail: it is conservative for "LB > 0".
- My synthetic check below agrees: at w = 2 the rejection rates sit below nominal.

---

## Part 2. New findings

### RB-1 (blocking: confirmation leakage). The exposure rule is applied inconsistently. By its own `gap` precedent `vsurge` and `rl3`'s `pdc` fade are exposed; by the lineage's own ground the follow-direction variants at range extremes are too

**Where.**
- Section 2: lines 98-106 (the rule), 117 (`gap`), 118 (`rl3`), 119-125 (`ext`, `vsurge`, totals) and 115 (`sweep`).
- Section 6.9's exposed column. Section 18 item 2.

**The rule as declared** (line 99-102). A variant is exposed when a directional reading on data covering 2022-2023
exists for "the same event or the same state at the same level or on the same feature, on either side", or when the
lineage counts it spent.

**Evidence.**

1. **The `gap` precedent.**
   - `gap` is wholly exposed by "program S's batch S3: the overnight gap and the regular-hours gap as a side all day,
     follow and fade one test (D-586, read D-588, NQ 2020 to mid-2026)" (line 117).
   - S3 read the **sign of the gap** as a side at P-16's offer marks. It read no threshold and not the screen's 09:00
     entry. Neither of S3's gap rules survived (D-588: one survivor, `lnbar1x4_follow`).
   - So the draft treats "the same sign, read at another design's moments, without this screen's filter" as exposure.
     That is right: a reading's information does not depend on its result.

2. **`vsurge` meets the same test.**
   - Its side is "`ret_5`'s ... sign ... the move's direction" (line 386). It is filtered by `vol_5 >= v_q`.
   - S1 read "momentum over 1, 2, 3, **5**, 10, 15, 30, 60 and 120 minutes" as a side at P-16's marks, follow and fade
     one two-sided test, on NQ 2020-01-01 to 2026-07-16 (D-578 (3), read D-580).
   - So `vsurge` is the five-minute momentum sign plus a volume filter. `gap` is the gap's sign plus a size filter.
     The structure is identical.
   - Line 120 calls `vsurge` "related, not exposed" because "no reading of a volume state" exists. The filter is not
     the side, and the `gap` row did not excuse `gap` for its |gap| >= g filter.
   - The sentence is also false as a fact. ORB3 and ORB5 searched a relative-volume filter (`relative_volume_min:
     [null, 1.00]`, `config/orb3_search.yaml`, `config/orb5_grid.yaml`) on NQ windows running to June 2025.

3. **`rl3:pdc:fade` meets the same test.**
   - `RL3Tickets` sets every ticket's side from P_ref, the close of the bar stamped 08:29 (`triggers.py` line 576). A
     ticket above P_ref is a resistance; one below is a support.
   - At `pdc`, the fade is therefore a buy at the prior close when P_ref > pdc, and a sell when P_ref < pdc. **Its
     side is sign(P_ref - pdc)**.
   - That is the sign of the library's own `gap` feature: "(the last close stamped <= 08:29 - prior RTH close) /
     atr14" (`features.py` line 187). It is also, up to the reference close, the sign S3's `gap_rth` and `gap_glbx`
     read.
   - So `rl3:pdc:fade` is "trade in the gap's direction, by a limit at the prior close" against `gap:extend`'s "trade
     in the gap's direction at 09:00". They share one state and one side.
   - The draft exposes the second (line 117) and not the first (line 118).
   - The lineage saw exactly this. RL3's G1 (`DRAFT_F-RL3` line 218) reads: "the overnight move, read on this window:
     the reason `break` at `pdc` is dropped **and the fade at `pdc` carries no level claim**".

4. **The follow effect, the lineage's own ground.**
   - `rl3`'s `break` at `on` is exposed (line 118) by "D-555's and D-592's follow effect". No Stage 2 row reads the
     overnight high or low as a level; the `sweep` row says so itself (line 115). So that exposure rests only on the
     generic short-horizon follow effect.
   - D-592 says of that effect: "read three times on the same NQ window; re-testing it on that window would reuse
     hypotheses already seen".
   - The same ground covers:
     - **`sweep:on:follow`**: a trade in the break's direction at the same extreme;
     - **`rl3:rn100:break`**: a breakout follow. The lineage keeps it only behind C1', a lift over matched non-level
       crossings (E-022; RL3 section 2 item 3 and section 9.3), "since the follow effect" could otherwise pass it.
       The screen has no C1'.
   - The draft keeps both confirmable.

5. **`ext`.** Its side is sign(c - MA60). It is not literally one of S1's rules (60-minute momentum is
   sign(c - c_{t-60}); there is also a position-in-the-60-bar-range rule), but it is very close to both. Under the
   `gap` precedent this leans to exposed. Under the draft's literal words it is "related".

**The failure it allows.**
- A `vsurge:with` pick is chosen on 2020-2021 and read on 2022-2023. Its side on every trade is the five-minute
  momentum sign that S1 already read, as a side, on 2020-2026, those two years included.
- If 2022-2023's sample carried a five-minute follow (or fade) component, it was in S1's reading before this file
  existed. The pick's "hold" is then partly a re-read of a seen sample. Yet it is credited at 0.025 / m_conf as a
  fresh confirmation, takes a forward slot and has LB credited as edge.
- `rl3:pdc:fade` is the same case with the gap's sign: a reading this draft itself counts as exposure for `gap`.
- With m_conf <= 5 there is no Bonferroni slack to absorb it. That slack is exactly what option (b) gave up.

**The worker's three doubts: which way is safe.**
- **(a) `ext` and `vsurge` confirmable.**
  - **`vsurge`: exposed.** This is not a judgment call. It follows from the draft's own `gap` row.
  - **`ext`: exposed is the safe reading.** Keeping it confirmable is defensible only under the narrowest reading of
    "the same feature", and that reading contradicts the `gap` row.
  - Section 18 item 2 already lets the lead rule them exposed at the pin, never after. For `vsurge` the text should
    state it.
- **(b) `sweep` at `on` confirmable while `rl3`'s break at `on` is exposed.**
  - The two rules are self-consistent only if rl3's `on` break is exposed purely by classification. But the
    classification's stated ground (D-592's follow effect) applies equally to a break-direction trade at the same
    extreme.
  - Safe and consistent: **`sweep:on:follow` exposed** (12 variants). `sweep:on:fade` can stay confirmable: a seen
    follow effect biases a fade's 2022-2023 reading **down**, which is conservative. The lineage says this in its own
    words: "The known follow effect works against a fade pass" (RL3 line 847).
  - By the same ground, **`rl3:rn100:break` exposed** (6), or kept confirmable behind a C1'-type conjunctive line
    declared now.
- **(c) `rl3`'s `pdc` break exposed only by the lineage's classification.**
  - Exposed is safe. It is in fact exposed by a reading (S3's gap sign, G1's ground), not by classification alone.
  - That same reading exposes **`rl3:pdc:fade`** (6).

**Remedy (a rule change).**
1. Add to the exposed set at the pin: `vsurge` (24); `rl3:pdc:fade` (6); `sweep:on:follow` (12); `rl3:rn100:break`
   (6), or a declared C1' line for it; and, as the safe reading, `ext` (24). Each gets its row and ground in section
   2.
2. State the rule's two clauses as they are applied:
   - a side equal to a side Stage 2 read on 2020-2026 at any moment, filters notwithstanding (the `gap` precedent);
   - a follow-direction side at a range extreme or a breakout (D-592's ground). Its mirror stays confirmable, with the
     reason written.
3. Recount: the totals, section 0's "204 of the 372" and "five categories", section 6.9's column, section 8's bound
   on m_conf (at most 3 or 4), and the test's `M_CONF` and phrases. Section 10's m = 5 row stays a conservative plan.

### RB-2 (blocking: EV and false pass). r0's forced-exit charge depends on an unpinned sigma that intraday seasonality biases, and the calibration said to catch it cannot

**Where.** Section 9, lines 459-469. Section 17, W1 to W3 (lines 678-685).

**Evidence.**
- r0 is `walk_net`'s net: gross zero, minus the expected costs. The forced exit's cost x_flat is now "the expected
  worst price of the flatten minutes under the driftless walk at sigma, less two ticks", with sigma "the session's
  one-minute standard deviation over its trailing window". The window's length is not given.
- `walk_net` takes x_flat as a constant per trade (`three_way_redraw.py` lines 264-283). The survey charges the
  engine's fixed flatten cost there, never a sigma-scaled excursion. So this is a new, sigma-dependent element.
- **The real path's two forced exits:**
  - at 15:10: the worst of the bars ending 15:08-15:10, less two ticks (`JOURNEY`, `worst_less_two`);
  - at a window: the adverse extreme of the window's first bar, less two ticks (`window_flatten_trade`, lines
    823-858).
  - Both read the volatility **of those minutes**: just after the cash close, or just before a scheduled release.
- **r0's sigma comes from bars before the fill.** For the morning categories (`vwap`, `sweep` and `vsurge` from 09:00,
  `ext` from 09:30) that window holds the 08:30 opening burst. NQ's one-minute volatility there is typically a
  multiple of the post-15:00 or pre-release minute's.
- **The bias, in numbers.**
  - Take a trailing sigma of 12 points against a flatten-minute sigma of 5. The expected adverse extreme of three
    one-minute bars is about 1.38 sigma: 16.6 against 6.9 points, an overcharge near 10 points. At a 50-point stop
    that is about 0.19 R a forced exit.
  - For a window flatten (one bar, about 0.8 sigma) the overcharge is about 0.1 R.
  - r0 is then too low, so e = r - r0 is too high.
  - The effect is weighted by r0's own probability of a time exit. That is near zero for a long T, but large for a
    trade filled minutes before a window. The new calendars put windows at 08:55-09:05 CT (the 10:00 ET releases) and
    09:25-09:35 CT (EIA), right after the morning fills.
  - K2 caps the real forced-exit share at 5 %, so the bias is bounded near 0.05 x 0.1 to 0.19 R, that is 0.005 to
    0.01 R.
  - The confirmation's SE is about 0.02 R for a five-a-session pick, so that is up to about a quarter to a half of an
    SE. At t\* of about 2.6 that roughly doubles the per-pick one-sided error, from 0.005 to about 0.011.
- **The draft's safeguard cannot see it.** Line 469: "r0's mean is checked by the calibration ... so an unstated
  offset fails the build". But W1 to W3 have session- or week-level volatility only, with no intraday shape and no
  quiet pre-release minute. The trailing sigma in a synthetic session equals the flatten minutes' sigma, so this
  offset is zero in every world.
- **The direction can also reverse.** A calm lunch window against a busier close would make r0 undercharge. That
  costs power and is safe. The point is that nothing bounds the unsafe direction.

**The failure it allows.**
- A confirmable `vwap:session` or `sweep:on` pick with no edge, with several percent of its trades flattened at a
  09:25 window or at 15:10, carries e_bar biased upward by a few thousandths of an R.
- Its LB clears zero more often than 0.025 / m_conf, and the calibration passes.

**Remedy (a rule change; either one).**
- **(i) Conservative and sigma-free (preferred).**
  - r0 charges every exit **at most** the real path's least possible cost: the time or window exit at the two ticks
    plus `EXIT_TICKS` only, never an expected excursion. Better still, each exit the minimum of the target, stop and
    flatten costs.
  - The real flatten is never better than the price at T less two ticks, because the worst of the bars from T on is at
    or below the open at T. So E[e] <= 0 under the null whatever sigma is.
  - The power cost is at most K2's share times the excursion. It is usually far smaller.
- **(ii)** Pin sigma's lookback, and give W1 an intraday U-shape plus a quiet minute before a scheduled window, so
  that the mean check can see the offset. Then add the anti-conservative mutation of r-1 (iv).

---

## Minor findings

- **r-1 (minor; the mutations as written can pass for reasons other than the declared statistic's merit).**
  - **(i) "An unclustered SE".** It must replace the **deciding SE** as a whole. If it replaces SE_s only, SE_w's
    weeks nest the sessions and carry W1's within-session correlation. max(SE_iid, SE_w) is then near the truth, and
    the mutation passes.
  - **(ii) "The week key shifted by one day".** Its direction must be stated. **+1 day** maps Monday-Friday to
    Tuesday-Saturday, all inside the same ISO week. That is a no-op, and it cannot fail. **-1 day** (Monday into the
    previous week, the error of keying a session by its 17:00 calendar date) fails robustly. In my synthetic check at
    104 weeks the rates were 0.078 / 0.023 at w = 1 and 0.070 / 0.016 at w = 2, against band edges 0.0626 / 0.0157.
  - **(iii) "z in place of t in W3"** fails only at w = 1. At w = 1 the rates were 0.068 / 0.025 and the line failed
    in every repetition. At w = 2 the positive skew keeps z's rates at 0.044 / 0.011, inside the band, so the mutation
    passes. Declare the bracket each world runs at (w = 1 for W3), or require each mutation to fail at a declared w.
  - **(iv) "r0 drops the costs"** errs in the conservative direction: e falls. It is caught only because the mean
    check is two-sided (r-3). Add the anti-conservative mutation, which the rate check sees: r0 charging the costs
    twice, or x_flat doubled. That also exercises RB-2's channel.
- **r-2 (minor; a likely third-cycle trigger).** The declared statistic itself can fail W3 for a correct build.
  - My synthetic check: 10 weeks x 5 sessions, one trade a session, a week effect carrying half the variance, binary
    outcomes, R = 2,000, 30 repetitions. At w = 1 the declared statistic's rates were 0.052 / 0.013 / 0.0075 at 0.05 /
    0.01 / 0.005. **It failed the pass line in 17 % of calibrations.** With 10 clusters, t on G - 1 degrees of freedom
    is only approximate for discrete outcomes.
  - At the confirmation's own cluster counts it is fine. W2-like, 104 weeks, w = 1: 0.0497 / 0.0101 / 0.0056. At
    w = 2 it is conservative.
  - Under section 17, a W3 failure stops the screen and sends it to diagnosis. Make W3 a mutation-detection world (z
    against t), with the declared statistic's W3 rates reported beside. Or read the declared statistic's pass line in
    W1 and W2 only.
  - This is not a false pass.
- **r-3 (minor).** The mean check ("within 2.576 ... of zero") is two-sided at about ±0.002 R in W1.
  - The real path's conventions are adverse by design: stop first on a tie; the fill bar counts a stop and not a
    target; a gap through a stop fills at the open; a limit fills only on a trade through.
  - So a correct build can sit below the band. Make the check one-sided (the mean at most +band, a negative offset
    reported as conservative), together with r-1 (iv).
- **r-4 (minor; the freeze chain's remaining gap).** Check (e) recomputes ids, exposure and m_conf only. The freeze
  file also carries x_q, v_q, the k values and RL3's cutoffs. Check (d) trusts run 1's manifest, which the freeze row
  does not pin.
  - So a two-file edit between run 1 and the freeze row passes (b) to (f): the freeze file plus the manifest, with
    the same ids and a different `rl3` cutoff.
  - Meanwhile `rl3` can be read on 2022-2023 under another declaration's id (Q-279 or F-13); it is refused only under
    this file's id.
  - Remedy: (e) recomputes **every field** of the freeze file from run 1's result file, and the freeze row pins the
    manifest's sha256 too.
- **r-5 (minor).** The once rule is keyed "of this declaration". A later declaration of the same mechanism could take
  its own `ts_confirm` on 2022-2023. Only section 13's sentence ("treats 2020-2023 as read for that mechanism") stops
  it. Key the ledger line by category as well, and have `ts_confirm` refuse any category already confirmed.
- **r-6 (minor; Q-279 and the pin-order condition).** **No conflict for the confirmable set.**
  - Q-279's text 3 reads `p14` and `rl3` at kind `pd` with the side `fade` (F-13 line 943, `"kind": "pd"`). Both are
    exposed here: `pd` is `pdhl`'s.
  - Its fix round keeps only pooled 2020-2023 resolution shares and in-memory trigger-side walks. That breaks nothing
    confirmable here.
  - **The wording, though, would fire.**
    - Line 136's parenthetical makes **any** `rl3` reading expose `rl3`'s `pdc`, `rn100` and `on` fade.
    - Pooled resolution shares at w ≠ 1 carry direction weakly (Q-279's red team, B-1 item 2).
    - In-memory walks cannot be certified absent by "the lead's check of `results/`".
    - So if Q-279 runs first, the condition either empties `rl3` for no reason or is certified falsely.
  - Remedy: "a reading of a level kind exposes that kind". Name Q-279's pooled shares and in-memory walks of `p14`
    and `rl3`-`pd` as readings of those, both already exposed. Or pin this file before Q-279's clean run.
- **r-7 (minor; ledger accuracy).**
  - `vsurge`'s row: the volume states read are the ORB3 and ORB5 relative-volume filter (NQ to June 2025) and
    D-128's family F volume surge (2009-2014, a prior). This is moot once RB-1 exposes `vsurge`.
  - Missing as related reads:
    - FV1 to FV3 (D-283, D-286, D-298; NQ through June 2025: continuation against reversion at the open, and
      displacement candles);
    - ORB6's `overnight_with` state (`config/orb6_grid.yaml` line 40).
  - `p14`'s row says this repository's readings "read no direction". `results/f13_resolution_map.csv` (trigger-side
    flatten counts by year) and Q-263's walk logs (real-path stop and target counts, 2020-2023) do read direction, per
    Q-279's red team B-1 item 5. `p14` is exposed anyway.
  - The open reversion's window is "2009-06 to 2019" in section 2 but "2009-06 to 2014-05" in section 18 (d). The
    config says 2009-06-01 to 2014-05-27.
- **r-8 (minor; unlabelled build-time choices).** Pin before the pin:
  - sigma's lookback (also RB-2);
  - "the reference design" whose walks set k\*(w) (section 5);
  - the `fills.yaml` cost profile, "named by key at the build" (section 5).
  After the pin each is a free choice made by someone who may by then have seen other declarations' 2022-2023 reads
  of `p14` or `rl3`.
- **r-9 (minor; seeds).**
  - W1's synthetic pilot, which sets the drift spread, needs its own stream, apart from the replicates' streams.
  - Fix the stream numbers in the file, or in a named build commit before any calibration run.
  - A failed calibration stays on record, and no stream is changed to pass it. Given r-2, that matters.
- **r-10 (minor).** Section 0's plain words ("204 of the 372", "Five categories have variants that are fresh") and the
  test's constants follow RB-1's recount.

---

## The brief's specific questions

- **The variant-level exposure rule and the ledger.**
  - The rule's form is right: never holds, no slot, no credit, fixed at the pin.
  - Its application is not (RB-1).
  - The cited Stage 2 rows check out against the vendored log:
    - A1 (D-460, D-469): `pdhl` among the 15 patterns, five bars late.
    - A4 (D-550, D-553, D-555): `brk` k = 30 and `pdhl`, at delays 0 and 5, follow equal to minus fade; NQ 2020-01-01
      to 2026-07-16.
    - S1 (D-578, D-580) and S3 (D-586, D-588), with the windows stated.
    - D-592's follow effect.
    - ORB6 (D-276 to D-281): `vwap_with` is the Globex VWAP from 17:00; `gap_with`; read on ORB3's windows to June
      2025.
    - The gap reversal (D-105 to D-112): ES 2009-06 to 2014-05.
    - The open reversion (D-124, D-125, and the config): NQ 2009-06-01 to 2014-05-27.
- **Doubts (a), (b) and (c).** Answered under RB-1:
  - (a) `vsurge` exposed by the draft's own rule; `ext` exposed is safe.
  - (b) `sweep:on:follow` exposed is safe and consistent; the fade may stay.
  - (c) exposed is safe, and in fact exposed by S3's gap sign, which also takes `pdc`'s fade.
- **The calibration.** W1 to W3, R and the one-sided pass line are sound in design. On the mutations:
  - the unclustered SE fails only if it replaces the whole deciding SE;
  - the week shift fails at -1 day and is a no-op at +1;
  - z for t fails at w = 1 but not at w = 2;
  - "r0 drops costs" fails only through the two-sided mean check, and tests the safe direction (r-1).
  - The declared statistic fails W3 about one time in six (r-2).
  - r0's real-data offset is in no world (RB-2).
- **Student's t on the winning SE's clusters.** Valid at the confirmation's cluster counts (G about 100 weeks or about
  490 sessions).
  - The df switch that comes with taking the max is harmless there. SE_w at G = 10 almost always wins in W3: it lost
    to SE_s in under 1 % of replicates in my check.
  - Positive skew at w > 1 makes the studentised upper tail conservative.
  - It is approximate at 10 clusters with discrete outcomes (r-2).
- **The once-only `ts_confirm` and the freeze.** Answered, except r-4 (thresholds and the manifest) and r-5 (per
  mechanism).
  - `ts_choose` contains "choose", so reader rule 3 already bars it from the held-out years whatever else is added.
- **The 2022+ refusals of the new sources.** Right as stated, and tested by planted defects.
  - They bind the six new sources under every purpose, but `p14` and `rl3` only under this file's id.
  - Since the choice is mechanical and the grid is fixed at the pin, a post-pin read under another id can reach the
    confirmation only through build-time free choices. Hence r-8.
- **m_conf at most 5, and section 10.** Correct as declared. I recomputed with `statistics.NormalDist`:
  - z = 1.960 / 2.576 / 3.818.
  - n_req at m = 5: 7,300 / 7,008 / 6,489.
  - MDE at m = 5: 0.1547 / 0.1094 / 0.0692 / 0.0489 R.
  - Power at m = 5: 0.0453 / 0.0924 / 0.2743 / 0.5865.
  - Section 18 (d): 2.45 / 5.47 / 1.41 / 3.16 points, printed as 2.4 / 5.5 / 1.4 / 3.2.
  - After RB-1, m_conf is at most 3 or 4. The m = 5 plan stays conservative.
- **Q-279 and the pin-order condition.** No substantive conflict, but the wording conflicts (r-6).

## What I tried that found nothing

- **Look-ahead, category by category, at bar-open stamps.**
  - `vwap`: bands from bars to t - 1; `reject` within 30 minutes; re-arming at VWAP.
  - `sweep`: alert at the close back inside.
  - `pdhl`: a cross with the previous close inside.
  - `p14`, `rl3`: as built.
  - `gap`: decided at 08:30, live at 09:00 or the first minute after a window. The windows are scheduled, so they are
    known in advance.
  - `ext`: t - 60 to t - 1, c at t - 1.
  - `vsurge`: t - 5 to t - 1, and the same slots of 20 prior days.
  - r0's T for a window flatten is from a scheduled calendar, so it is known at the fill.
  - The shift-invariance test (section 6) is the right guard.
- **Held-out reads.** None is possible. There is no `Judged-block reads:` line (the test checks `RD.declared_purposes`).
  `ts_choose` is barred from the judged block by reader rule 3. 2026-07-17 on is refused outright.
- **Mechanical routes against the null on the real path.** Every one I checked is conservative:
  - stop first on a tie;
  - the fill bar counts a stop;
  - a gap through a stop fills at the open;
  - a limit fills only on a trade through, so it is already a tick adverse at the fill;
  - the window flatten is at the bar's adverse extreme, measured from the fill (`window_flatten_trade` lines 846-852);
  - the 15:10 flatten is at the worst of three bars;
  - the book's skipping is optional sampling on past information.
  RB-2 is the one route that is not conservative.
- **The split-sample logic of option (b).** The picks are a function of 2020-2021. Kill B and m_conf are fixed before
  the freeze. The exposed picks never hold. The K lines at stage C are conjunctive with LB, so they only make passing
  harder.
- **The counts.** 4 + 24 + 8 + 8 + 6 + 4 + 4 + 4 = 62 settings and 372 variants. Exposed 48 + 24 + 24 + 72 + 24 + 12
  = 204. Confirmable 168. The test's planted-miscount and planted-exposure checks bite.
- **Seeds.** One block, two roles, children `[seed, stream, i]`, all of one length. No `[seed, stream]` role. No seed
  literal in the text.
- **Vendored files and engine identity.** Nothing under `vendor/` is touched. The cited functions exist
  (`triggers`, `lever_space`, `survey_route`, `s1_range`, `resolution_range`, `walker`, `modes_terms`,
  `trigger_sides`, `reader`, `results`). The walk is `JOURNEY`. The window flatten is E-223 M-4's as built.
- **News.** E-372 (6)'s scope is met: the calendars held, plus a declared data item for the 10:00 ET and EIA times.
  The flatten's origin is named as ours. MNQ is treated conservatively.

## What I could not check

- **The size of RB-2 on NQ.** It needs NQ's one-minute volatility by minute of day. I specify the experiment instead
  of running it:
  - **What:** on 2020-2021 bars only, the median of the trailing-window sigma at each category's fill minutes,
    against the realised adverse extreme of the 15:08-15:10 bars and of each window's first bar. Direction-free.
  - **Cost:** light, one process, under the lock, a few minutes.
- **Whether the S1 and S3 sides at P-16's marks overlap enough with `ext`'s and `sweep`'s offers** to matter in
  numbers. This could be measured without outcomes on 2020-2021: the share of each variant's offers whose side equals
  S1's `mom60`, `rangepos60` or `lbrk5` side, or S3's `lnbar1x4` side, at the nearest mark. That is light. I did not
  run it, and RB-1's remedy does not depend on it.
- **Whether Q-263's walk logs include any `rl3` kind other than `pd`.** I did not open them. If they do, r-6's remedy
  applies to that kind.
- **The build.** Whether the reader's new purposes, the per-category ledger and the full-field recomputation are
  built as written is for the build's review.

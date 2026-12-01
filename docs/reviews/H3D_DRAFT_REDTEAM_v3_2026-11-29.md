# Red team: H3-D's declaration draft, text 3, a full read (2026-11-29)

**Target.** `prereg/DRAFT_H3_three_way_deciding.md`, wt/wt-h3a at e3b7ee3 (merge base master 30ef0a5), 691 lines.
Its LF sha256 is `c041f8bf11457300aa210f9564ab3c47fb51ef67f504e1f05adaf7ccf68fc5ca`, which I recomputed from the
working file and which equals the brief's. The worktree's `git status` was empty before and after my checks. Against
master the branch adds five files and edits none (`git diff --stat master...HEAD`): the draft,
`extended/h3d_seeds.py`, `extended/h3d_rules.py`, `docs/plans/scripts/three_way/h3d_plan.py` and
`tests/test_h3d_draft.py`. H3's build files and `tests/test_three_way_design.py` are therefore unchanged.

**Read against.**
- E-316 on master (rulings (1) to (5); (3)(a) to (f)).
- E-314, E-312 and E-015.
- `prereg/H3_three_way.md`.
- The pinned design note at 93e5248 (2.6, l.466-492).
- My two earlier notes: `docs/reviews/H3D_DRAFT_REDTEAM_2026-11-29.md` and `..._v2_2026-11-29.md`.
- F-13's draft at wt/wt-fs1 cf0de24 (l.588-598, l.845-866, l.1009-1013, l.1050-1066).
- F-13's seed module at wt/wt-fs2 (`INDEX_RANGES`).
- The H3 runner's take and race (`extended/three_way_firm.py` l.20-32, `three_way_journey.py` l.274-300,
  `three_way_baseline.py` l.28-40).
- The cost records: `docs/plans/SPEED_PROFILE_2026-11-27.md`, `docs/reviews/BUILD_W32_H3_2026-11-19.md` (m-5,
  l.270-285) and `docs/reviews/BUILD_FIRMPATH_2026-11-20.md` (N4).

**Runs.** All were light, and none wrote anything in the tree. The scripts are in the scratchpad.
- `h3d_plan.py` ran, and its output equals Appendix A (l.546-634) byte for byte after LF normalisation (89 lines).
- `tests/test_h3d_draft.py` and `tests/test_three_way_design.py` ran with no cache and no bytecode: 69 passed and 1
  skipped (the F-13 disjointness test, until `survey_seeds.py` lands on master).
- Exact arithmetic on `h3d_rules` (the size rule with and without the hold, a dependence-free version, the planted
  control at the deciding size, and a plug-in pass line). Its figures are quoted below as arithmetic from declared
  constants; none is a result.

**What I did not do.** I read no bar, no held-out outcome and no held-out calendar file, no NQ from 2026-07-17, and no
result file. No seed value is quoted here: seeds are named by role only.

**The brief's hints.** The brief lists the rulings to check and asks open questions. One input does lean toward an
answer: E-316 (3)(f) records that "the red team confirms the direction" of the independence assumption. I did not take
that as given and checked it from scratch (section 3, v-1). As stated, I do not confirm it.

## Verdict: **must be re-declared** (BLOCK): one blocking finding, V-1

Text 3 answers N-1 to N-4 and n-1 to n-12, and every E-316 ruling holds in the text, with one exception: the pipeline
line.
- **The reduced form**, which the cost arithmetic makes the near-certain form, reads its pass line "at D3's S2 P3
  rate". That is a plug-in estimate shared by every world, and it about doubles the line's false-pass level (V-1 (a)).
- **The journey form** has no declared calibration of its planted design's tilt (V-1 (b)).

The remedy is small: one sentence and one stream. But it changes a declared rule, so it is blocking under E-207 (2).

There are eight minor findings. Two of them matter for planning, not validity:
- the 96-hour budget is out of reach at both declared sizes, by two or more orders of magnitude, at any lane-trade
  cost this repository has measured (v-4);
- the cost formula leaves out P3's pools, probably the largest single cost (v-3).

## 1. Text 2's findings, checked against text 3

| finding | status | where (draft lines unless named) |
|---|---|---|
| **N-1** the pipeline's layout | **answered** (a new defect in the planted design: V-1) | l.332-346: two histories a world at distinct history words, each an independent S2 resample, "never one a prefix of the other"; l.337-341: the embargo, with the shared-source approximation stated and its share printed; l.342-346: search-stage coins at c x `PIPE_STRIDE` + i, the pass line's J seeds in a disjoint range **and** on a different history word (doubly disjoint); l.347-348: the reduced form's normals a declared stream; l.158 (R-9) and l.455-456: F-13's stage code equal to the build commit its pinning row names. Code: `h3d_seeds` l.97-112 and l.176-188; Appendix A l.582, l.619-627; test l.352-366. F-13's indices (wt/wt-fs2 `INDEX_RANGES`, at most 83) and cells (F-13 l.1009-1013, about 1,070) lie below `PIPE_STRIDE` = 128 and `PIPE_CELLS_MAX` = 2^14. |
| **N-2** the history as the replicate | **answered** (the control is weak: v-2) | l.223-224, l.260-264: a line's n counts histories (worlds), one seed set of J each; l.316-317: the full-J check likewise; l.303-305: D1's pooling kept by stochastic dominance, with the reason D3's has none; l.275-277 and `h3d_rules` l.143-166: the planted control. **Structural guard:** the D3 arm and E-015 streams allow exactly one seed range of J a history (`h3d_seeds` l.103-105, l.165-167), so a runner cannot draw a second seed set on a D3 history without `check` refusing it. |
| **N-3** the intersection-union reading and E-015 | **answered** | l.264-267 and `h3d_rules.power_line_passes` (l.46-47): one-sided 0.95, no split, with the intersection-union argument stated correctly; l.268-271 and `e015_passes` (l.116-118): the point estimate decides, the bound beside; l.271-277 and Appendix A l.555, l.564-579: the effective power (0.8135 and 0.8202), the gate's joint pass and its union false-fail budget at declared truths; l.300-302: why 11 lines rather than 13. |
| **N-4** `check` binds a key to its stream | **answered** | l.418-422; `h3d_seeds.check(stream, role, kind, part, fields)` (l.250-262) refuses an unknown stream, another role, kind or part, and any field outside the **named** stream's own ranges; `STREAMS` gives one use to a name (l.237), and `validate` refuses a repeated name (l.216-218); the planted control (test l.339-349): P3's pool keyed at D3 history r refuses, and so do D3's arms keyed in the pool's range. The binding is still only as good as the runner's choice of name, which is a build review item. |
| n-1 | answered | Every E-314 citation is now (3)(a) to (i) (l.20, 27, 143, 171, 176-177, 182, 531-537); none of the old (1) to (9) remain. |
| n-2 | answered | l.176, l.177 |
| n-3 | answered | l.171 ("A second departure ... 6.1 (l.781)") |
| n-4 | answered | l.105-107: the gate's starts are the first N - H_g + 1 sessions, by a declared reading; the refusal covers dimension and limit horizons only. |
| n-5 | answered | l.207-209 |
| n-6 | answered | l.317-320 |
| n-7 | answered | l.444-447, l.456; `block_collisions` and `refuse_unless_f13_disjoint` (`h3d_seeds` l.265-277) read `BLOCK`; planted control at test l.385-389; run-time refusal at l.392-395; the skip stated (l.447, test l.398-403). |
| n-8 | answered | l.475-478; `tests/test_three_way_design.py` is unchanged against master. |
| n-9 | answered | l.349-355, l.371; `PIPE_JOURNEY_MAX_HOURS` = 48 |
| n-10 | answered | l.331 (per stage and in all), l.356-359 |
| n-11 | answered | l.219-221; `D2_POOL_SEEDS` and `D2_FULLJ_SEEDS` (`h3d_seeds` l.107-108, l.159-162); test l.368-373 |
| n-12 | answered | test l.565-601: a closed list of held-out-date statements, each required to be used, with planted failures (l.595-600) |

## 2. E-316's rulings, checked in the text

- **(3)(a) holds.** Each power line is read at one-sided 0.95 with no split, and E-015's clause at its point
  estimate; see N-3 above.
  - An observation, not a finding: the clause at a true rate of exactly pi\* passes with probability 0.5083 at
    n = 2336 (Appendix A l.557). The gate's joint pass then falls to 0.2431 (l.568), whatever the power lines do.
  - So if W42-R2 sets a single limit, and sd\* adds no slack, the gate is close to a coin flip on that clause.
  - That is the ruled point-estimate reading, and Appendix A prints it. I record it so the lead reads Q-189's
    `limits_set` with it in mind. I do not re-raise it.
- **(3)(b) holds.** The history is the replicate, with the control; see N-2 above and v-2.
- **(3)(c) holds, except the pipeline's planted design and its reduced-form pass line (V-1).** Distinct keys, disjoint
  pass-line coins, the embargo stated and F-13's commit read by key are all as ruled.
- **(3)(d) holds.** `check(stream, ...)` with the P3-pool control; see N-4 above.
- **(3)(e) holds.** The minors are answered.
- **(3)(f), the joint sizing rule.**
  - **2336 and 816 are what the rule gives.** `least_histories()` returns 2336 at margin 0.03 and 816 at 0.05, by
    exact arithmetic.
    - The search loop is correct. When m is the first failing size in [n, 2n], every n' in (n, m] has m inside its
      own window, because m <= 2n implies m/2 <= n < n'. So jumping to m + 1 skips no valid size.
    - I scanned (2n, 4n] at both margins and found no size failing beyond the window.
  - **The hold-to-2n reading is sound.** It is a conservative, arithmetic-only choice.
    - Without the hold, the least size meeting the target is 2284 (joint 0.8009) and 784 (joint 0.8010).
    - Between those sizes and the declared ones, sizes such as 2335 and 815 fall back below 0.8. This is the
      count's sawtooth.
    - The hold avoids landing on a tooth, at a cost of 2.3 % and 4.1 % more histories. Over [n, 2n] the joint
      minimum is 0.8016 (at 2340) and 0.8064 (at 820).
    - One point needs recording: v-5.
  - **Is the independence assumption conservative? Not as argued; but it does not matter at the declared sizes**
    (v-1).
    - Harris's inequality needs every pass event to be increasing in one common order on independent coordinates.
      A line's pass is the planted arm beating each baseline on the **same** coin uniforms. A uniform that lets a
      baseline win its race lowers the paired difference, while the same uniform read by the planted arm raises it.
      So the event is not monotone in the coins, and the history coordinate has no order at all.
    - Across classes (S1, S2, the pipeline) the keys are disjoint, so the product is **exact** there. The open
      question is only the five lines within a class, which share histories and baseline coins.
    - **The dependence-free (union) bound** is P(all pass) >= 1 - sum of the lines' fail probabilities. It gives
      0.8006 at n = 2336 and 0.8166 at n = 816, both at least 0.8, **under any dependence**.
    - Sizing by the union bound with the same hold would give 2388 and 832.
    - Since only the declared n is run, the 0.8 target holds as declared, whatever the dependence.
  - **The fallback is chosen by price alone.** The D-probe writes no outcome column (l.367-368), and the switch
    compares a price with a constant.
    - Two qualifications: the price formula is incomplete (v-3), and the "new row" branch is timed after D1 and
      D2's outcomes (v-4).
  - **The pipeline's worlds take the same size.** `PIPE_R = D3_R_CLASS` (`h3d_seeds` l.64; l.295-299).

## 3. New findings

### V-1 (blocking): the pipeline's planted design is under-declared, and its reduced-form pass line is a shared plug-in

**Where.** l.323-331 and l.349-355. `h3d_seeds` l.93-101 (`P3_POOL_HIST`) and l.172-188.

**(a) The reduced form's pass line.**

*The evidence.*
- l.353 says "the pass line at D3's S2 P3 rate". Read as written, a world carried through the stages passes the
  held-out line with probability p-hat, D3's observed S2 P3 rate. p-hat is **one** estimate, shared by all 2336
  worlds.
- The count is then Binomial(n, c p-hat) given p-hat, where c is the stages' carry probability. Its variance adds
  c^2 Var(p-hat), which the Clopper-Pearson bound over n worlds does not count. With n_D3 = n, that term is the same
  order as the binomial one.
- I computed the line's false-pass probability exactly at a true pipeline power of 0.7999, just below pi\*:
  - 0.1020 at a true S2 P3 power of 0.85 and c = 0.941, against 0.0484 for an exact reading;
  - 0.1095 at 0.83;
  - 0.0835 at 0.90.
  - In each case the P3 line itself passes, so the intersection-union test does not catch it.
- The reduced form is near-certain to be used: the journey form at 2336 worlds of F-13's stages (768 designs and more,
  84 seed indices, every search start) will be priced far above `PIPE_JOURNEY_MAX_HOURS` = 48 (v-4).

*The failure it allows.* When the stages carry the planted design with probability about 0.94, and S2's P3 power is
about 0.85, the pipeline line passes about one time in ten. The gate then passes a pipeline whose power is below pi\*
at twice the declared level. This is the N-2 failure (a bound invalid for the replicate structure), back inside the
pipeline.

**(b) The journey form's tilt.**

*The evidence.*
- l.325 says "the planted design is the best baseline plus P3's tilt at delta\*". P3's epsilon is set **per history**
  on that history's pool (l.185).
- But `P3_POOL_HIST` covers coin words for histories r in [0, `FULLJ_HIST[1]`) only, that is D3 and the full-J check.
  No stream holds a pool for either of a world's two histories.
- The text does not say whether the tilt is fitted on the search-shaped history (the stages) or the held-out-shaped
  one (the pass line), or on both.

*The failure it allows.* A builder who reuses D3 S2 history w's epsilon for world w draws no new key, so `check` does
not refuse. The planted design then sits at a delta that differs from delta\* on the world's own histories by the
spread of epsilon between histories, and the pipeline's power moves by an undeclared choice. A builder who adds a pool
stream edits a declared module after the pin.

**The remedy.** Declare both forms' planted design.
- **(a)** In the reduced form, world w's pass-line outcome is **D3 S2 history w's own P3 pass indicator** (D3's
  history index `D3_HIST["S2"][0]` + w, w < n). This is exact: carry_w and the indicator come from disjoint keys, so
  the product is i.i.d. Bernoulli(c p) across worlds. It is also free. The alternatives are the pass line run as a
  journey on the world's held-out-shaped history, or a bound that carries p-hat's error (for example the product of
  the two one-sided 0.975 bounds).
- **(b)** In the journey form, a declared pool stream for each world, with the history its epsilon is fitted on named
  (the held-out-shaped one, since the pass line is where delta\* is defined), and the stages' tilt at that epsilon.
- In both: a test that a pipeline key outside these streams refuses, and Appendix A printing the new stream.

### v-1 (minor): the Harris/FKG sentence does not hold as stated; a dependence-free bound gives the same sizes

**Where.** l.285-289, `h3d_rules` l.65-71 and l.94-97, and Appendix A l.560 and l.564 ("positive dependence raises
it").

**The evidence.** See section 2: the pass events are not shown to be increasing in a common order, and in the coins
they are not.

**The failure it allows.** None at the declared sizes. Under any dependence the joint pass is at least 0.8006 and
0.8166. But the sentence states a theorem whose premise fails. A later text that resizes by it, for example at another
line count, could undershoot.

**The remedy.** Replace the argument with:
- the product being exact across classes and the pipeline (disjoint keys);
- the union bound, valid under any dependence, printed at both declared sizes (0.8006 and 0.8166, from
  `h3d_rules`);
- positive association within a class stated as plausible, never relied on.

No rule and no number changes. E-316's "the red team confirms the direction" should not be carried into the pin row.

### v-2 (minor): N-2's planted control cannot fail, and its contrast is not shown at the deciding size

**Where.** l.275-277, `h3d_rules.CONTROL_LAW` (l.166) and `clustered_pass_prob`, Appendix A l.580, and test l.431.

**The evidence.**
- Under the declared rule each history gives one Bernoulli at its own power. The count is then i.i.d.
  Bernoulli(mean), so the control's spread never enters: 0.000033 is just the tail at 0.78, and no implementation of
  the rule can fail it.
- The contrast against faulty pooling is printed at 200 draws (0.1318). At the deciding size, 117 histories x 20 sets
  = 2340 draws, the declared law (mean 0.78) passes the faulty pooling with probability 0.0257, **below** 0.05. So at
  the size D3 uses, the printed control would not show the defect it is there to show.
- A boundary law separates them at that size: ((0.5, 0.99), (0.5, 0.60)), mean 0.795, gives 0.1661 pooled against
  0.0112 i.i.d.

**The failure it allows.** None today: the stream layout is the real guard (section 1, N-2). The control is not
evidence of it.

**The remedy.**
- Print the control at the deciding size with a law near the boundary.
- Name the stream layout as the guard.
- When the runner is built, add a runner-level mutant: D3's count over a synthetic two-power history mix, which a
  pooled count fails.

### v-3 (minor): the price that chooses the fallback leaves out P3's pools and does not say which horizons it sums

**Where.** Appendix A l.561-562 and l.563, and l.289-292.

**The evidence.**
- The formula is histories x (13 + 16) arms x J x |E_h| x h x tau x c, plus the pipeline.
- It does not include P3's pools (l.185). Each D3 and full-J history (4772 in all) carries one pool of
  `P3_POOL_SETS` x J = 100 J seeds for **each bisection step** and **each of the 5 nonzero grid sizes**.
  - At about 7 to 10 steps that is roughly 3500 to 5000 J-units of plant runs a history, against D3's 29 J-units of
    arms a history.
  - That is two orders of magnitude more than the term the formula prices.
- "|E_h| starts x h sessions" names one horizon. The parts read the dimension horizons (`wave42.HORIZONS`) and the
  gate's H_g with its N - H_g + 1 starts.

**The failure it allows.** The switch to the 0.05 size and the n-9 switch are read "from the price alone". With the
dominant term missing, a probe can price D3 inside the budget when it is not, and the run then overruns its slots. A
mid-run change of size would then be the only way out, which is the selection that l.291 forbids.

**The remedy.** Add P3's pools (steps x sizes x `P3_POOL_SETS` x J a history), the full-J part and the sum over
horizons, including H_g, to the printed formula and to the D-probe's price.

### v-4 (minor): the 96-hour budget cannot be met at either size; the "new row" branch is the expected path, and its timing should precede D1

**Where.** l.289-292, l.367-374, `h3d_seeds.D3_BUDGET_HOURS`, and Appendix A l.563.

**The evidence** (from the declared formula only):
- 96 hours at two workers allows c x S <= 10,204 µs per history-arm-seed at n = 2336, and 29,200 µs at n = 816. Here
  S is the lane-trades a history, arm and seed: the sum over starts of h x tau.
- The repository's measured lane-trade costs:
  - 43 to 70 µs a race trade on H3's runner (BUILD_W32_H3 m-5, l.270);
  - 127 µs a walk trade (l.272);
  - about 280 µs on the replay path (SPEED_PROFILE: 0.035 s a lane at h 63 with about 2 trades a session);
  - 1.2 ms on the firm path (BUILD_FIRMPATH N4).
- At 43 µs the budget therefore needs S <= about 240 (n = 2336) or about 680 (n = 816). One horizon of 63 sessions
  from 100 starts at one trade a session is already S = 6,300, which is about 2,550 hours at 2336 and about 890 at
  816, before P3's pools (v-3) and the pipeline.
- Only the arithmetic's most optimistic assumed cost (0.05 µs, `three_way_arith.COSTS_US`) brings the declared S near
  the budget. That speed is three orders faster than anything measured.

**Is 96 hours reasonable?**
- As a ceiling it is reasonable: four days of the one-heavy-job machine, in twelve `PART_CAP_H` slots.
- As an expectation it is not. Both declared sizes will price over it, so the declared path ends at "the probe reports
  and the lead rules under a new row before D3 runs" (l.291-292).
- That is valid (the rule is never loosened, and no D3 outcome exists). But "before D3 runs" lets the row follow D1's
  and D2's outcomes (section 16 item 4 runs D1 and D2 first). D1's and D2's outcomes carry little information on D3's
  power, but they are this declaration's outcomes.

**The remedy.**
- Read the ruling's timing as "in the split row after the D-probe, before D1 starts". The price is known then.
- Say now what that row may change without weakening a safeguard:
  - the beside arms (P3's four other grid sizes and P2's three levers: 7 of the 13 S1 arms and 7 of the 16 S2 arms),
    with their pools, on a declared subsample such as each class's first `D3_N_MIN` histories;
  - a compiled or vectorised path admitted under its bit-for-bit identity (Q-220);
  - or a larger budget, which is the lead's to set.
- Never the margin, the probability, the floor or the line rule.

### v-5 (minor): the hold's confirmation is not in the record

**Where.** l.497-499: "the hold `SIZE_HOLD`, the drafter's reading, confirmed there" (E-316 (3)(f), as amended).

**The evidence.** E-316 on master, including its amended (f), does not mention a hold. The only "hold" in the row is
"would hold the joint pass below its target".

**The remedy.** The pin row records the hold, with its arithmetic: 2284 and 784 without the hold, 2336 and 816 with
it. Or section 19 cites where the confirmation was given. The hold itself is sound (section 2).

### v-6 (minor): the gate's whole joint pass at the sizing point is not printed

**Where.** Appendix A l.561 and l.564-579.

**The evidence.**
- The size rule targets the 11 power lines: 0.8177 at pi\* + 0.03.
- The table of joint passes prints the whole gate (adding E-015's two clauses, the two size controls and the full-J
  check) at true powers 0.80, 0.85, 0.90, 0.95 and 0.8202, **not at 0.83**.
- From the printed figures, at 0.83 with E-015's rate at 0.85 the whole gate passes with about 0.8177 x 0.9411, which
  is about 0.77, below the 0.8 the reader may take the size to give.

**The remedy.** Print that row, and say that the 0.8 is the power lines' own. No rule changes.

### v-7 (minor): Appendix A's pipeline ranges are printed as closed intervals

**Where.** Appendix A l.582 (`h3d_plan.py` l.104-106).

**The evidence.** "[0, 2^21]" and "[2^21, 2^21 + J]" read as overlapping at 2^21. The streams are half-open
(`PIPE_SEARCH_INDICES`, `PIPE_PASS_INDICES`), and the streams table prints "[lo, hi)".

**The remedy.** Print "[lo, hi)".

### v-8 (minor): S2's block for the long-run gate's history-null reading departs from F-13's wording, unstated

**Where.** l.179 and l.218-221. F-13 cf0de24 l.848.

**The evidence.**
- F-13's history null asks for "history blocks at least as long as the composite's longest horizon (252 sessions;
  504 for the long-run gate's reading)", and F-13 cites H3-D for its generator.
- H3-D's S2 uses a mean block of 252 for every reading. That meets the pinned note's 2.6 ("a mean block at least
  h\*").
- But it does not meet F-13's 504 for the gate, and under the stationary bootstrap most blocks are shorter than
  their mean.

**The failure it allows.** None that decides. D2 decides nothing, but its history-null rate for the gate would be
printed on blocks F-13 says are too short.

**The remedy.** Either D2 reads the gate on a mean-504 resample (a declared stream in D2's history range), or the
departure is stated and F-13 amended to the pinned note's form.

## 4. What I tried that found nothing

- **The hashes.** The draft's hash equals the brief's. H3's build files and the seed-guard test are unchanged
  against master.
- **Appendix A against the script.** They are equal. Section 8's counts are products of the declared constants:
  12, 120, 8, 4, 8, 11 + 2 = 13, 2, 6, 24, 4, 91, 6, 15 and 2, with arms 13 and 16 (`GATE_POWER_LINES` = 11).
- **The rules' code.**
  - `cp_lower` and `cp_upper` are the Clopper-Pearson beta quantiles.
  - `smallest_passing` bisects on a bound that rises with the count.
  - `e015_passes` and `e015_pass_prob` use the same threshold, including the case where PI x n is an integer.
  - `SIZE_CONF` and `D1_CONF` match the text (0.975 over two size controls; 1 - 0.05/12 over D1's 12 counts).
- **Seeds.**
  - Every (role, kind, part) group of uses is disjoint, and `validate` refuses an overlap at import.
  - The pipeline's search and pass-line coins are disjoint by history word and by index.
  - P3's pools (coin words `P3_POOL_BASE` + r) share no coin key with D3's arms (test l.375-383).
  - The reduced form's normals are in plant 2, apart from P4's plant 1 and the smaller-J key's plant 0.
  - H3-D's seeds share none with F-13's block. F-13's held-out coin role is F-13's own, so the calibration never
    draws the test's seeds.
  - No role is used outside `three_way_seeds.ROLE_USE`, and no seed value appears in the draft (the guard test
    passes).
- **Look-ahead.**
  - S1's v(t) is read on bars closed before the session.
  - The regime threshold v\* and S1's estimators come from the search years only, and the fit reads no P&L.
  - S2's joins read the resampled sessions before them, and under the mirror the mirrored ones.
  - The race's barrier nets the stop-side exit cost, L = min(l, room - e - x_s), fractional (`three_way_firm`
    l.27-28).
  - The take is decided at the fill on L_fill = min(l, room - e - max(x_s, x_f)), and a floor-bound account fails at
    the fill (`three_way_journey` l.278-292). All of this is H3's frozen build, unedited.
- **The held-out years.**
  - The only read is the calendar's dates through R-6's file and sha256, recorded in the ledger (l.107-110).
  - The `Plan` and `refuse_held_out` refusals are cited.
  - There is no `heldout_*` read and no read of the confirmation window.
  - The no-purge reasoning holds for synthetic histories.
- **Choices after outcomes.**
  - Every H4-dependent input is a run-time read by key (R-1 to R-9).
  - Section 19 lists what existed and what the drafter had seen.
  - The text's new constants are arithmetic choices, and no H3-D outcome exists.
- **The intersection-union test over the four baselines on S2**, each at the full level, paired on D3's arm seeds
  (l.256-258).
- **The pipeline's competitors** are on disjoint seeds and therefore independent. F-13's cells share coin indices,
  and common random numbers reduce selection luck, so the independent competitors are the conservative end. With
  n-10's caveat, this direction is sound.
- **The family level.** It is 0.05 / (13 x 14), re-declared if k moves, with lookups from k = 14 to 20. The verdict
  is set at 0 % denial, the placement off and the Focused Trader Program off, with the gate at D-145's 25 % (l.93).

## 5. What I could not check

- **The real cost.** The D-probe, the runner and S (which needs R-6's starts) do not exist yet. v-4's arithmetic
  uses the repository's measured toy costs and assumed start counts. It shows orders of magnitude, not a price.
- **The format of R-9.** Whether F-13's pinning row will name its build commit in a form R-9 can read by key. F-13's
  draft speaks of "the pin row's citation of the build" (cf0de24 l.594) and of the go row naming "the runner commit
  the calibration ran on" (l.1061). These are consistent with R-9, but no key format is fixed in either text.
- **E-015's slack.** The W42-R2 values (Q-189 has not run), and so the slack that decides E-015's clause (section 2,
  (3)(a)).
- **The drafter's statement.** That the drafter opened no H4-B reading: there is no record.

## Verdict: **BLOCK** (must be re-declared)

V-1 changes a declared rule: the pipeline line's pass outcome in the reduced form, and the planted design's
calibration in the journey form. Without it, the gate's eleventh power line can pass at about twice its declared
level. Everything else is minor and can be fixed with a diff check: v-1 to v-8, of which v-3 and v-4 should be
settled before the pin, since the budget path depends on them.

**Proposed decision row:**

| E-NNN | 2026-11-29 | **H3-D's text 3 (wt/wt-h3a e3b7ee3, LF sha256 c041f8bf11457300aa210f9564ab3c47fb51ef67f504e1f05adaf7ccf68fc5ca): the red team's full read BLOCK, one blocking finding** (scratchpad `lead/H3D_DRAFT_REDTEAM_v3_2026-11-29.md`; `h3d_plan.py`'s output equal to Appendix A; 69 tests passed, 1 skipped as stated). N-1 to N-4 and n-1 to n-12 answered; E-316 (3)(a) to (e) hold in the text. (3)(f) holds: 2336 and 816 are the rule's sizes, the hold-to-2n reading sound (2284 and 784 without it), the fallback chosen by price. But the Harris/FKG argument does not hold as stated (the pass events are not monotone in the shared coins); the dependence-free union bound gives 0.8006 and 0.8166 at the declared sizes, so the sizes stand under any dependence, and E-316's "the red team confirms the direction" is withdrawn (v-1). **V-1 (blocking):** the pipeline's reduced form reads its pass line at D3's S2 P3 rate, a plug-in shared by every world, so the line's false pass is about 0.08 to 0.11 against its 0.05; and the journey form has no declared pool or history for the planted design's tilt. Remedy: world w's pass outcome is D3 S2 history w's own P3 indicator (exact, free), and the journey form's pool is declared on the held-out-shaped history. Minor: v-2 the N-2 control cannot fail and its contrast is not at the deciding size; v-3 the price omits P3's pools and the horizon sum; v-4 the 96-hour budget is out of reach at both sizes at every measured lane-trade cost, so the lead's ruling is to come in the split row before D1, with what it may change declared now (beside arms on a subsample, a compiled path, the budget; never the rule); v-5 the hold's confirmation recorded in the pin row; v-6 the whole gate's joint pass printed at the sizing point (about 0.77); v-7 half-open ranges in Appendix A; v-8 S2's mean-252 block for the gate's history-null reading against F-13 l.848's 504. Text 4 corrects V-1 and gets a full re-read; the minors are checked on its diff. | The note; E-015, E-207 (2), E-312, E-314, E-316; `prereg/H3_three_way.md`; F-13 cf0de24 l.594, l.848, l.1061; `docs/plans/SPEED_PROFILE_2026-11-27.md`; `docs/reviews/BUILD_W32_H3_2026-11-19.md` m-5. |

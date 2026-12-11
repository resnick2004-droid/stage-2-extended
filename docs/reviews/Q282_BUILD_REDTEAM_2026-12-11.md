# Red team: Q-282's build (the DLL election, A14; Q-203c's carried minors) -- 2026-12-11

Target: `wt/wt-levels` at e5ab3d3 (`git diff master...wt/wt-levels`, merge base a98116c, 16 files). Read against the
brief `docs/briefs/Q-282_2026-12-11.md`, the Q-203c review's m-1, m-2, m-3, m-5 and m-6
(`docs/reviews/Q203C_BUILD_REDTEAM_2026-12-10.md`), the record's entries `dll_offer_status` and
`back2funded_dll_discount` (`config/rules_extended.yaml`), the vendored engine (`lockstep.py` 433-512, 670-760, 1500-1511,
2030-2150; `sizing.py` 281-298, 483-509, 750-830) and the race (`extended/three_way_baseline.py` `RaceOver`). Read-only.
Nothing committed. The brief's list of "interpretations to judge" was read as a list of questions. It was not taken as
the answer, and each one was checked against the code.

## Verdict: **stands with readings**

There is no blocking finding. The day's room is the engine's own min(cushion, limit + the day's P&L). The race's loss
barrier is taken at that binding room, net of the entry and stop-side costs. It is fractional and never rounded. A race
loss books exactly the room, so no race exit goes past the day's limit or the floor. A walk's flatten past it is
clipped by the engine, under the existing m-1 convention. A limit day stops the session and is not a failure. The
limit rides through Back2Funded. The doubled cap exists only on the election's rules. With the election off, the
records digests on the toy equal master's. All 7 mutants die. One of them dies only on the module's own guard (m-4
below). The six findings are minor. Two are rulings the lead should record (m-3, m-6). The rest are latent guards or
test gaps.

## Findings

### Blocking

None.

### Minor

**m-1 (minor): the day ends on any unsized trade while the day's room binds, whatever made the size zero.**
- Where: `extended/dll_election.py` `ElectedDraw.__call__`, the test `int(st.unsized) > u0 and binds`.
- Evidence: the vendored draw counts a trade as `unsized` in two cases (`sizing.py` 281-298, 816-822):
  - the day's room cuts the size to zero micros (the case the brief means);
  - the trade's own risk per micro exceeds its dollar risk, at any room.

  The registered stand-aside does not catch the second case: its `min_risk_share` is 0.0
  (`fv3_corrected_portfolio.yaml` 139-140).
- A synthetic check of this: `C:\Users\resni\AppData\Local\Temp\claude\197752aa8b2362c7\6f0cd798-5de7-4477-904b-098db415d2bc\scratchpad\q282_unsized.py` (session scratch), run against the branch's module. Cushion $2,000, nothing
  lost today, so the room is $1,000 and the day's room "binds". A wide-stop trade goes unsized. Result:
  `day_ends = 1`, and the next, narrow-stop slot never reaches the draw. It would have sized at the $1,000 room.
- The failure it allows: an elected design loses the later slots of every session in which a wide-stop alert comes
  first. That biases A14's reading against the election. It matters only under A3 `all` or `cap`.
- Why it is not blocking: on the survey's own designs the route's stop band holds every stop at or under the design's
  risk over a micro's dollars a tick (`stop_band.csv` `wide_ticks` = risk / tick value; `lever_space` 382-385). The
  allowance never falls below 20 micros, and A17 floors its risk at one micro. So today the zero comes only from the
  room cap.
- Remedy: end the day only when the room made the zero. That is, require the base's `last_trade["room_capped"]`, or
  that the uncapped count was at least 1. Add a stand-in whose zero comes from its own stop, and a test that the day
  continues.

**m-2 (minor): under RTP with the election, A17's funded goal can sit on the wrong payout path.**
- Where: `extended/survey_runner.py` `job_args`. The A17 refusal now fires only when `election is None`.
- Evidence: under RTP, an RTP Combine activates with `policy_override` on the Consistency path (`lockstep.py`
  1500-1503, 2089). `state_sizing` computes b* from A5 alone. The child test asserts that A17 under RTP with the
  election is admitted.
- The failure it allows: a design with A5 `standard` under RTP with the election sizes its RTP-activated Consistency
  accounts toward the Standard path's doubled b*. The declared sizing rule is then misstated on those accounts.
- Why it is minor: the verdict runs with placement off (`base_job`: `ConductModel(rtp=False)`), so this is not
  reachable there.
- Remedy: keep A17 refused under RTP with or without the election, or read b* from each account's own path.

**m-3 (minor; a ruling to record): under the election, the funded leg is cut to the day's room only when A17 is on.**
- Where: `extended/survey_replay.py` `StateSizedDraw._day_cut` (A17 only), against `ElectedDraw`, which cuts nothing.
- Evidence: with A17 `none`, an elected funded trade keeps its registered size, and the race takes its barrier at the
  day's room. With A17 on, the same trade is cut to the whole micros of that room, and a zero ends the day. Where the
  floor binds, neither case cuts (the builder's interpretation 1).
- What this means: both are zero-edge races, so there is no EV leak. But under the election, comparing A17 levels
  mixes the state rule with a funded day-cut that the base does not get. Interpretation 1 is sound: a funded account
  has no out-of-room end, and the brief's (2) speaks of A17. It is still a modelling choice of the kind the Q-203b
  docstring left to "Q-282's to rule".
- Remedy: the lead states the rule in the merge row (A17 only, as built, or every elected funded trade). The family
  that searches A14 x A17 then declares it.

**m-4 (minor): mutant 7 is killed by the module's own refusal, so the oracle it names is never shown to bite.**
- Where: `tests/q282_child.py` `mutants()` #7. The plain `FundedAccount` makes `check_election` raise
  `ReplayRefused`, which is caught as "killed".
- The gap: the oracle `dll_on_every_account` is never run against a mutant. That contradicts the docstring's "each
  killed by an oracle above -- never by the module's own checks alone". The other six are oracle kills (run here:
  `python tests/q282_child.py mutants`, all 7 true).
- Remedy: in #7, bypass `SRP.check_election` (patch it to return the election) and assert that the oracle reports "the
  limit".

**m-5 (minor; latent): `Route.design_id` and `Route.point_id` do not carry A14.**
- Where: `survey_parts.expand` drops the job keys before `survey_route.route`. `Route.design_id` gets `route.phase_w`
  but no A14.
- Today: the survey's caches key on the design dict, which carries A14 (m-1 of Q-203c is closed, and the child's
  `minors` shows two entries for two designs differing only in A14). Only the playbook reads `Route.design_id`, and it
  refuses the election.
- Remedy: when the playbook states the election, put A14 into `Route.design_id` the same way as `route.phase_w`.

**m-6 (minor; readings to report beside any A14 verdict): assumptions the election's money rests on that the ledger
does not state.**
- The doubled cap and the limit are carried through a Back2Funded reactivation. `back2funded_dll_discount` (12060405)
  makes the DLL a choice at reactivation checkout. It says the DLL "stays with the account for its full lifetime".
  Nothing verified says the doubled cap survives a reactivation. The brief's (3) directs the carry.
- The limit is kept through a Combine reset. This is unreachable on the survey's path (`reset_failed_combines` stays
  False).
- These discounts are not modelled, and all of them work against the election:
  - the $10 a month off the 50K NAF Combine (the builder's interpretation 3);
  - the $50 off a reactivation with a DLL;
  - the activation discount, which the record leaves unstated.
- A day-bound fill failure (L_fill not above `EPS` where the day's room binds) books nothing and ends the day
  (`three_way_baseline` E-247). The floor's analogue books the room. Under A3 `one` this cannot happen, because the
  day's only trade sees the room min(cushion, $1,000). Under A3 `all` or `cap` it spares at most the room, which is
  under the trade's entry and exit costs.
- Remedy: list these beside the A14 reading. The Back2Funded cap carry gets a rules-verifier read before a held-out
  verdict leans on it.

## What I tried that found nothing

- **The room and the barrier.**
  - The engine hands every draw `min(cushion, dll + day_pnl)` (`lockstep.py` 455, 708). `ElectedDraw` passes it
    through unchanged.
  - `RaceOver._law` takes `L = min(stop d, room - e - xs)` and `L_fill` with `max(xs, xf)`.
  - The child's `barrier_oracle` rebuilds L from the facts and the ledger's room, and checks fractional L and unequal
    exit costs. The floor-room mutant gives L 997.5 against the oracle's 966.24 at a room of 1,000, and is killed.
  - Ties (cushion equal to the day's room) count as the floor: a failure, which is right.
- **A limit day is not a failure.** The engine sets `active = False` and books nothing failed. The failure mutant is
  killed in both the scripted accounts and the toy. The out-of-room end is read on the floor only
  (`out_of_room(c.B, c.F)`, `levers_path` 1033, 1252), which is the builder's interpretation 5 and is right.
- **The cap.** It is read only at a request (`levers_path` 763, 1167), and `PPLock` takes it from the engine.
  `check_terms` holds the quote to the ledger and the engine's caps. The off-job keeps `rules is base.rules`. The
  cap-without-election mutant is killed.
- **The carry.**
  - `CombineAccount.reset` keeps `dll` when no RTP limit is set.
  - `reactivate` passes `dll=a.dll` on the elected class.
  - An elected class refuses another limit.
  - The child's `compose` checks every account's limit across reactivations.
- **A17 under the election.**
  - It reads the bound account's `B` and `B - F`, not the barrier. Its funded goal is b* at the doubled cap, which is
    `cap / frac` on the engine's request (`modes_rules.b_star`) and matches the oracle.
  - It ran here: `python tests/q282_child.py a17` is ok. Day-bound and cushion-bound cases are counted, and so are the
    funded cuts.
  - A17 under RTP without the election stays refused (interpretation 2, sound: RTP's limit reaches unbound accounts
    mid-path).
- **The election off is byte-identical.** It ran here: `off` is ok. All six digests equal `q203c_child.MASTER_DIGESTS`,
  and the job objects are equal. Off the election, the diff adds only refusals and keyword pass-throughs.
- **The carried minors.**
  - m-1: the table and preparation caches hold separate entries, and a design that disagrees with its call is refused.
  - m-2: refused by name in `route_table_keys` and `route_report`.
  - m-3: the probes run at the path's class, and the mutant (probes at the vendored class) is refused.
  - m-5: the refusal names its cause. End to end, 7 unbooked openings were each read at the opening's w.
  - m-6: refused, and not refused where the base holds.
  - It ran here: `minors` is ok, and the 14 in-process tests pass.
- **Look-ahead.** Every new read is the account's state before the trade, or the session-start balance and floor. No
  bar is read.
- **Seeds.** The build adds no randomness. The coin keys (alert, lane) do not change, so elected and unelected designs
  are paired on the same uniforms and starts. Ending a day early consumes no stream.
- **Held-out and vendored.** The diff touches nothing under `vendor/`, reads no bar, and uses the synthetic toy only.
- **The F-13 draft.** It is unpinned (E-311, E-380) and shelved (E-384). The one edit adds `extended/dll_election.py`
  to the deciding-files line that `survey.closure_files` requires. It is mechanical and changes no rule. Its A14 row
  still reads "dropped", which is true of F-13.
- **The marker move.** `tests/test_survey_screen.py` lost its gated exemption because `survey_screen.py` changed. It is
  now `records`-marked and still runs in the full fast tier (the m-7 reasoning of the Q-203c review). This is not a
  weakening.

## What I could not check

- The identity at 4 paths under `run.lock` (heavy), and the tip's fast-tier verdict line. These are the hand-back's to
  report.
- The cost of each design reading under the election.
- Whether `survey_parallel` would ever pickle a value that holds the dynamically made `Elected*` classes. Their
  `__qualname__` is not a module attribute, so pickling would fail loud (`WorkerRefused`), never silently.
- The `elected`, `accounts`, `compose` and `refusals` child sections. I read them but did not run them.
- Test-tier cost: the `mutants` section took about 32 s here, and `tests/test_q282_dll.py` runs eight child sections in
  the fast tier, as Q-203c's does. Under E-384 (2), weigh whether it should be path-triggered.

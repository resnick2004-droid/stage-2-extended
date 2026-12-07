# F-XX: the trigger screen on NQ's search years (family TS, Q-280) -- draft

**Status: a draft, first text (Q-280, 2026-12-07). Nothing of it is built, run or read.** No bar has been read for it,
no offer counted, no level computed and no outcome of any trade computed. It is pinned, if ever, by the sha256 of its
LF text in a decision row; nothing declared is edited after that, and a change is a new family under a new row. The id
`F-XX` is the gatekeeper's to replace at the pin. **It spends no k**: it never reads a session from 2024-01-02 on,
which the reader refuses it (E-204; the held-out test's declaration takes NQ's one k, k = 13 the next).

**Its brief and the operator's rulings.** Q-280's brief (the lead's, 2026-12-07), then four messages of the lead the
same day carrying the operator's rulings, each answered here:

1. **Categories and grids** -- each trigger is a category with a declared grid of variants; each category's best
   variant is chosen on 2020-2021 by a declared rule and must hold on 2022-2023, which the choice never read, at a
   bound counted over every variant of every category; only holding categories go forward; a staged grid if the
   brute force is too big (sections 6, 8, 9, 15).
2. **The news rule and the accounts** -- Topstep's Tier 1 window (key `tier1_news_window_bounds`, article 13613539,
   read 2026-12-06), the lead's default of the same window around every other scheduled release, and five accounts in
   total, evaluations and funded together (section 5).
3. **Latency by entry type** -- a market order chasing an alert takes L = 5; a resting order at a level marked before
   the alert is latency-free (section 5, and each category in section 6).
4. **Brackets and entries as counted variants** -- each category screened at a small declared set of brackets and its
   natural entry types, all counted; a trigger carried forward with its best (bracket, entry) pairing chosen on
   2020-2021; the confirmation's variants frozen and pinned by sha256 before any 2022-2023 outcome is read; a failed
   confirmation removes the category (sections 5, 9, 13, 16).

**Why the family template and not the design-search template.** This text follows the section order of
`prereg/TEMPLATE_family.md` (supply gates before any outcome, a choice block then a block read once, its kill rules
and its count), adapted, with the years and ledger wording of `prereg/TEMPLATE_design_search.md` section 2. The
design-search template does not fit: it declares a journey survey under zero edge (the lever space, the redraw, the
three-way test, the composite, the pass line, the deciding-files line, the membership event), and a trigger screen has
none of these -- it reads trades on the real path, direction kept, and hands candidates to a survey. Its headings would
also mark this file as a design search (`tests/test_design_search_template.py`'s T-1 scan), and a design search of
Topstep on NQ is a candidate **member search** of the held-out test (the design-search template section 2); this
screen must never be one. The family template's judged-block line is not carried: the screen has no judged block and
the file carries no `Judged-block reads:` line.

---

## 0. In plain words (for the operator)

**What it does.** It tests whether a trigger -- a rule that says "trade now, this way" -- wins more often than chance
on NQ, before any trigger enters the full survey. Each trigger is a **category** with a small grid of settings (for
the VWAP reversion: the anchor, the band's distance, the entry event, the side), each traded with its natural order
types (a market order five minutes after the alert, or an order resting at a level known in advance, which needs no
wait) and at six brackets (the stop at two widths of the recent daily range, the target at one, one and a half or two
times the stop). Every setting, entry and bracket is written below before any data is read: nine categories, 70
settings, 420 variants in all (372 if the opening-range breakout stays closed, section 2). All trade on the real price
path with the house's news windows, one position at a time and at most one trade a day on each of five accounts.

**How it chooses.** On 2020 and 2021 only, each category's best (setting, entry, bracket) is picked by a fixed rule.
Those picks are written into a file whose fingerprint is recorded in the log before anything of 2022 or 2023 is read;
the runner refuses to read those years until then. Each pick is then read once on 2022 and 2023. It **holds** if its
average gain per trade over what a fair coin would give at the same bracket stays above zero after a margin that pays
for having tried all 420 variants. Up to four holding categories go forward. A category that does not hold is removed,
never sent back to tuning. Nothing from 2024 on is read.

**What it can and cannot see (section 10).** Telling a 47 % trigger from a 45 % trigger at one to one takes about
4,900 independent trades for one variant tested alone, and about 13,700 at the margin for 420 variants. Two years hold
about 490 trading sessions; at five trades a day at most, a variant has at most about 2,440 trades there, and trades
on one day are not independent. **So this screen cannot confirm a two-point edge, with any grid size**; it can
confirm an edge of roughly five to eleven points of win rate, depending on the category's supply. A small true edge
will most likely read "not held". Shrinking the grid does not fix this (the margin grows only with the logarithm of the
count); more years of data would. Section 18 gives the options.

**What a fail means.** A category whose pick does not hold is removed from this screen, its variants counted; nothing
of it is rerun, re-tuned or re-chosen. If no category holds, nothing goes forward and the survey keeps its two
triggers (`p14` and `rl3`) as declared. The screen removes nothing from the survey.

## 1. Hypothesis: the mechanisms, their sources, each sign stated in advance

The screen tests nine mechanisms. **No sign is assumed:** each category carries both sides (the break and the fade,
the reversion and the continuation) as counted variants, because the published evidence goes both ways on index
futures and none of it is on NQ in these years with these brackets. A mechanism with no published source is said to be
untested.

| category | the mechanism | sources | sign stated in advance |
|---|---|---|---|
| `orb` | early-session order flow sets a range whose break carries (momentum) or is absorbed (fade) | Crabel 1990, *Day Trading with Short Term Price Patterns and Opening Range Breakout*; Stage 2's ORB1-ORB6 on NQ (D-275, D-281: closed) | none: both sides counted |
| `pdhl` | stop orders cluster beyond the prior session's high and low; a cross triggers them | Osler 2003, *Journal of Finance*, "Currency orders and exchange rate dynamics"; Osler 2005, *Journal of International Money and Finance*, "Stop-loss orders and price cascades in currency markets" (currencies, not NQ) | none |
| `vwap` | execution algorithms benchmarked to VWAP pull price back toward it; a stretch far from it can also mark a trend | Berkowitz, Logue and Noser 1988, *Journal of Finance*, "The total cost of transactions on the NYSE" (the VWAP benchmark); untested on NQ here | none |
| `sweep` | a run beyond a visible level that fails (a close back inside) leaves the triggered stops filled and the move spent | Osler 2005 (above), the cascade's reversal; untested on NQ here | none |
| `p14` | Stage 2's 30-minute-bar breakout timing (`brk30`) | Stage 2's registered P-14 (its trades redrawn there; its direction never credited) | none |
| `rl3` | resting tickets at pre-session levels: the break and the fade at the level itself | `prereg/DRAFT_F-RL3_resting_levels.md` section 1 (the F-01 and F-02 lineage) | none |
| `gap` | the overnight gap against the prior regular close fills or extends after the open | untested on NQ here (the feature library's `gap`) | none |
| `ext` | a move far from its trailing hour's mean reverts or continues | untested on NQ here (the feature library's `ext_ma60`) | none |
| `vsurge` | a volume surge with a sharp five-minute move carries or reverses | untested on NQ here (the feature library's `vol_5`, `ret_5`) | none |

## 2. Prior exposure and the held-out read ledger

**What has already read these bars for these mechanisms.** The screen's two halves are inside the search years, so
"unread" here means unread by **this screen's choice**. Where an earlier program chose a trigger's specification on
data covering 2022-2023, that category's confirmation is **exposed**, labelled so in every report, and still read.

| prior read | what it read | which category | what it means here |
|---|---|---|---|
| Stage 2's P-14 (registered on Stage 2's whole development window, through mid-2026; F-13's section 0) | its pattern and k chosen on years that include 2020-2023 and the held-out years | `p14` | its 2022-2023 confirmation is **exposed**; if carried, its held-out reading is on this ledger and the level is printed nominal |
| Stage 2's ORB1-ORB6 (D-275, D-278, D-281: 2020 to June 2025) | the 08:30 opening-range breakout, its retest, VWAP and gap filters | `orb`; `vwap` and `gap` touched only as ORB6's filters | `orb`'s confirmation is **exposed**; its held-out years were read to June 2025; and **the branch is closed by the operator's own stopping rule** (D-277, D-281), see below |
| F-01 (E-003; withdrawn under E-007 (a), k = 10 spent) | nothing: withdrawn before any read | none (its levels are `rl3`'s and `pdhl`'s) | no exposure; its k is spent and is not this screen's |
| F-02 (withdrawn before any read, E-094 (3) (b)) | nothing | none | no exposure |
| F-03 (k = 12 spent; closed at stage B, E-192; its choice block 2021-01-04 to 2023-12-29 read, its judged block never read) | the opening's timing at P-16's coin side, by volatility states | none of the nine (no F-03 state is a trigger here) | the bars of 2021-2023 were read for other questions; **no held-out year was read by F-03**, and F-01 read none either -- so no category's held-out years were read by F-01 or F-03 |
| Family B (`prereg/DRAFT_F-B_multifeature.md`, parked, E-208) | nothing: never pinned, never run | `gap`, `ext`, `vsurge` use its library's features | no exposure |

**The held-out read ledger** (CHARTER 3.6 (b)), each "written after this reading; no figure cited": Stage 2's P-14 read
NQ through mid-2026 (`p14`); Stage 2's ORB1-ORB6 read NQ to June 2025 (`orb`). While either is carried, the held-out
test prints its level nominal for it (E-203 S-2's form). This screen adds nothing to the ledger.

**The opening-range breakout is closed unless the operator reopens it.** Stage 2 D-281 closed the 08:30 NQ
opening-range-breakout branch "for good" under the operator's own stopping rule (D-277: "closed for good applies to
the defined hypothesis and specification -- a genuinely different execution hypothesis may be researched later; ORB6
is never resurrected by a new parameter combination"), and E-007 (b) keeps `or30` out of any level family "until the
operator rules (D-281 (3))". Q-280's brief names the opening-range breakout from the operator. A changed stop, target
and latency is a new parameter combination, not plainly a genuinely different hypothesis. **So `orb` enters the screen
only if the lead's pinning row cites a decision row recording the operator's ruling that reopens it** (answering D-281
(3) and E-007 (b)); otherwise its 48 variants are dropped at the pin, before any read, the total count is 372 and the
bound is read at 372 (sections 8 and 10). Nothing else in the screen is a rule "defined on or triggered by the opening
range" (E-036 M3-2's definition): `vwap`'s session anchor holds the opening's bars inside its average without being
such a rule, and is disclosed here as E-036 asks.

## 3. Contract fit and conduct (CHARTER section 4, item by item)

| item | the screen's answer |
|---|---|
| stops in the stop band, above the cost floor | each bracket's stop k x T(d) is refused outside `lever_space.stop_caps()` (the route's `no_trail`, `below_floor`, `above_cap`, by `survey_route.stop_on`); a refused day stands aside and is counted |
| at least five minutes from alert to order, by hand | by entry type (section 5): a market order chasing an alert goes live at alert + 5; an order resting at a level marked before the alert is published at least five minutes before it can fill (`triggers.check_latency` with the latency-free cell, `lever_space.latency_cells`) |
| one position at a time, five minutes flat between trades | the book of section 5: one position open at a time across the five accounts, `triggers.GAP_MINUTES` flat after an exit |
| at most 5 % of trades reaching the 15:10 CT flatten, overall and in every year | kill line K2 (section 11), per variant and bracket, on each half's years, a news flatten counted as unresolved |
| realised risk within 10 % on at least 90 % of trades | kill line K3 (Stage 2 D-308) |
| no entry before 07:35:00 CT on a BLS 08:30 day; FOMC statement days out | `triggers.admit` (E-007 (d); CHARTER 4) |
| the news windows | section 5: Topstep's Tier 1 window and the lead's default around every other scheduled release; the closed window 08:30-08:59 |
| **conduct tier 1** | no hedging (one position at a time, so never two opposite positions); no simulator-fill exploitation (no breakeven move, lever S7 dropped; fills by the repository's rules); no maximum size into major news (one contract unit per trade, never inside a window); no trade copied across accounts (each trade on one account); nothing that conceals a pattern |
| conduct tier 2 modelled and off; tier 3 priced, 0 % denial in any verdict | the screen reads trades, no account outcome; tiers 2 and 3 belong to the survey |
| firm rules only from the verified ledger or a row verifying them | every rule read by its key; `tier1_news_window_bounds` is loaded only once it is in the record under its row (section 18, item 4) |
| no automated or API order entry | every trigger is a hand-executable alert or a ticket placed by hand ahead of time: a time, a level, a side and an order type |

## 4. Data, years and the confirmation window (dates, fixed now)

- **Development:** NQ 1-minute bars 2020-01-02 to 2026-07-16, of which this file never reads a session after
  2023-12-29 (the reader refuses it). **This screen reads only the search years, 2020-01-02 to 2023-12-29** (E-208),
  through `extended/reader.py` (the one door).
- **The choice years:** 2020-01-02 to 2021-12-31. Every choice, threshold, quantile and cutoff of this screen is read
  here, and nothing else.
- **The confirmation years:** 2022-01-03 to 2023-12-29. Read once, by run 2 (section 16), only for the frozen picks;
  **no other variant's trade on these years is ever computed**. A feature's causal look-back from a confirmation day
  into late 2021 (a trailing range, a prior day's level) is allowed (CHARTER 3.6 (d)); a choice reading 2022-2023 is
  never.
- **No embargo is needed between the halves:** every trade resolves by 15:10 CT of its own session, and no label of
  one half overlaps the other's sessions; features only look back.
- **Nothing from 2024-01-02 on is read**: not the held-out years (2024-01-02 to 2026-07-16, on
  `results/q82_judged_sessions.csv`), which the reader refuses to every purpose of this file; and never the
  confirmation window, NQ from 2026-07-17, a purchase, read only for a registered carried design (CLAUDE.md
  "Windows").
- **The volatility terciles:** each session's T_ny(d) (`trail20_range_pts` of the `ny` session, `extended.vol_descriptive`)
  cut at its terciles over the choice years' sessions -- a calendar of ranges, no outcome -- and the same cut points
  applied to the confirmation years.

## 5. The common execution: the entries and their latency, the brackets, the book, the walk and the costs

Every variant is traded the same way; only its offers, its entry and its bracket differ.

- **The clock and the offers** are the trigger library's (`extended/triggers.py`): an offer carries its moment (the
  alert, its decision slot, the live slot), its level and its entry type, and **its side comes from the variant's own
  rule** (`extended/trigger_sides.py`'s form: the side computed from the trigger's information, never the coin's). An
  offer is admitted by `triggers.admit` (FOMC statement days out whole; a calendar void day out; on a BLS day no entry
  before 07:36; no order going live inside a window) and traded by `triggers.execute`.
- **The entry types and their latency** (the operator's ruling of 2026-12-07; each category in section 6 names its
  own):
  - `market` -- **a market order chasing an alert: L = 5** (`triggers.REFERENCE_L`): live at alert + 5, filled at the
    open of the first bar stamped at or after it. L = 3 and 2 are the survey's lever T4, not screened.
  - `limit` -- **a limit at a price known at the alert: L = 5**: live at alert + 5, at the price at the alert
    (`walker.price_at`) or the level the alert names, working `limit_window_min` (lever T6), filled only on a trade
    through by a tick at its price, never better; void if marketable at live.
  - `ticket` -- **a resting order at a level marked before the alert: latency-free**: the level is frozen at its
    publish time; the order (a fade limit at the level, or a break stop one tick beyond it, `triggers.order_for`) is
    placed by hand at publish time and works from at least five minutes later, so every declared L is met by one
    timing (`lever_space.latency_cells`' latency-free cell, as RL3's tickets are; `triggers.check_latency` with
    latency None). The trigger's event is then the fill itself; no chase.
  - `scheduled` -- **a market order at a time fixed in advance, its decision known at least five minutes before:
    latency-free** (P-16's marks' form, `triggers.P16Marks`): live at the scheduled minute.
- **The brackets** -- six for every setting and entry, each a counted variant: **the stop** k x T_s(d), T_s(d) the
  session's `trail20_range_pts` of the session the order goes live in (`s1_range.LEVER_SESSIONS`), read from bars
  closed before the alert, rounded half up to whole ticks, at least one, refused outside the caps
  (`survey_route.stop_on`); **k in {k_1, k_2}**, the two geometric third points of that session's k range in
  `results/s1_range.csv` as `s1_range.load_range` returns it (raw sha256 checked against `s1_range.PINNED_SHA256`):
  k_1 = lo^(2/3) hi^(1/3), k_2 = lo^(1/3) hi^(2/3); each **capped at k\*(w)** of the resolution map
  (`resolution_range`, `results/f13_resolution_map.csv`) where that file is committed at the pin; the values per
  session are computed by this rule and written in the pinning row, never typed here. **The target w in {1, 1.5,
  2}**: floor(w x stop) whole ticks. **6 brackets** = 2 x 3. No breakeven move, no time stop, no partial exit.
- **The windows** (`triggers.Window`, kind `news`, by `triggers.release_window`): no entry and no fill on the bars
  stamped from 5 minutes before to 5 minutes after (a) each of Topstep's Tier 1 releases (CPI, NFP and PPI at 07:30
  CT; the FOMC decision at 13:00 CT and its press conference at 13:30 CT; the key `tier1_news_window_bounds`, article
  13613539, read 2026-12-06) and (b) **every other scheduled release** of the pinned calendars -- the BLS 08:30 ET
  schedule (`vendor/stage2/data/release_days_0830_*.csv`), the FOMC minutes (`config/calendar_fomc_minutes.csv`, E-050)
  and BEA's GDP releases (`config/calendar_bea_gdp_releases.csv`, E-334) -- the same five minutes either side, the
  lead's default; **and the closed window**, the bars stamped 08:30-08:59 every day (E-202 (2)(a), E-223 M-8). A
  working order is cancelled at a window's start (a ticket re-written after it, `triggers.segments`); a position open
  there is booked by `triggers.window_flatten_trade` (E-223 M-4). The window minutes are parsed from the record, never
  typed in code.
- **The book (the operator's rules).** Per variant, the user holds **five accounts in total**, evaluations and funded
  together (the operator's ruling of 2026-12-07). A session's admitted offers are taken in order of their live slot:
  an offer is taken only when no position is open and no order of the variant is working (a one-cancels-other group
  is one order), and its live slot is at least `triggers.GAP_MINUTES` after the last exit; each taken trade goes to the
  next account in rotation that has not traded that session, so **at most one trade per account per session and at
  most five a session**. An offer arriving while busy is skipped (counted). No two positions, same or opposite side,
  are ever open at once. **Accounts are a counting device only:** no balance, rule or payout is simulated. The
  single-account population (the session's first taken trade only) is reported beside (section 12).
- **The walk** is the trigger library's journey walk (`triggers.JOURNEY`: to the bar ending 15:08 CT, the flatten at
  the worst of the bars ending 15:08-15:10 less two ticks): ties on a bar read stop first; a resting entry's fill bar
  counts a stop touch and not a target touch (feature-rules section 3, the fill-realism rule for one trade's own
  outcome); a stop entry gapped through fills at the bar's open plus slippage.
- **The costs:** Stage 2's per-contract costs at the stop (`atlas_a3.fee_by_stop`; `vendor/stage2/config/fills.yaml`,
  the profile the survey's route uses, named by key at the build), the stop exit at `stop_slippage_ticks`, a limit
  target at `target_slippage_ticks`, through the walker's `Costs` and `net_r`. **Dollars** at one MNQ contract and at
  one NQ contract, each at its tick value (`modes_terms.tick_values()`) and its own costs.

## 6. The categories and their variant grids (the trigger table)

**Common to every category:** bars stamped at or before alert - 1 minute only, of the day and earlier days
(feature-rules section 1); every level frozen when its window's last bar closes and used only after; every feature
normalised (atr14, a range, or a time-of-day median, each from the past only, `extended/features.py`); the regular
session's alerts no earlier than 08:55 (live 09:00, after the closed window) and no later than 13:00 CT unless stated;
section 5's entries, brackets and book. **Each category's grid is complete here; no variant is added after any read.**
A **setting** is a category's trigger rule with its axes fixed and its entry type; a **variant** is a setting at one of
the six brackets. A variant's id is `<category>:<axis levels in the order written>:<k>:<w>`.

**The look-ahead guard, for every category:** the shift-invariance test of feature-rules section 2 -- every bar
stamped at or after the alert (for a ticket, its publish time) replaced by a fixed-seed random walk, and separately
deleted, leaves every offer of the day up to that time (its alert, live slot, level, side and entry) unchanged, over
many alerts, the session's first minutes, a roll and a DST change -- written before each source's code (section 17).

### 6.1 `orb` -- the opening-range breakout (enters only on the operator's reopening row, section 2)

- **The level:** the opening range's high and low over the bars stamped 08:30 to 08:30 + n - 1, frozen at 08:30 + n.
- **The entries:** `market` -- the first one-minute close above the high or below the low at or after the freeze,
  alert at that bar's end, live at alert + 5 (L = 5); `ticket` -- both tickets published at the freeze, live from the
  later of the freeze + 5 and 09:00, one-cancels-other, working to 13:00 (latency-free).
- **The side:** `break` -- with the move (for `ticket`, a buy stop one tick above the high and a sell stop one tick
  below the low); `fade` -- against it (for `ticket`, a sell limit at the high and a buy limit at the low).
- **At most one trade a session** (the first break, either way).
- **Axes:** n in {15, 30} minutes; entry in {`market`, `ticket`}; side in {`break`, `fade`}. **2 x 2 x 2 = 8
  settings; x 6 brackets = 48 variants.**
- **Bars read:** the session's bars stamped 08:30 to alert - 1. The 15-minute range's tickets cannot work before 09:00
  (the closed window), which the variant states.

### 6.2 `pdhl` -- the prior day's high and low, break and fade

- **The level:** the prior regular session's high and low (bars stamped 08:30-14:59 of the previous trading day,
  `triggers.rl3_levels(kind="pd")`'s levels and void rules: a roll, the store's first day, an abbreviated or void prior
  day voids them).
- **The entries:** `market` -- from 09:00, the first one-minute close beyond the level by at least one tick, the
  previous close inside it (a cross, never a session that opened beyond); alert at that bar's end, live at alert + 5
  (L = 5); each level arms once a session; `ticket` -- RL3's `pd` tickets exactly (`triggers.RL3Tickets("pd",
  cutoff)`: published at 08:30, live from 09:00, latency-free; the cutoff by RL3's rule of section 6.6 on the choice
  years). **RL3's `pd` kind is screened here only**, never again in `rl3`.
- **The side:** `break` -- with the cross (for `ticket`, the break stop one tick beyond); `fade` -- against it (for
  `ticket`, the fade limit at the level).
- **Axes:** entry in {`market`, `ticket`}; side in {`break`, `fade`}. **2 x 2 = 4 settings; x 6 brackets = 24
  variants.** Alerts and fills to 13:00 CT (`market`) or the cutoff (`ticket`).
- **Bars read:** the prior day's regular session; the day's bars stamped to alert - 1 (to 08:29 for `ticket`).

### 6.3 `vwap` -- VWAP-distance reversion and continuation

- **The line and its band:** VWAP_t = sum(tp x v) / sum(v) and sigma_t = sqrt(sum(v x (tp - VWAP_t)^2) / sum(v)) over
  the anchor's bars stamped up to t - 1, tp = (h + l + c) / 3; a band at VWAP_t +/- b x sigma_t; at least 30 bars in
  the anchor, else no offer. The band moves every minute, so no order can rest at it ahead of time: **every `vwap`
  entry is `market`, L = 5.**
- **The event:** `beyond` -- the first one-minute close beyond the band; `reject` -- after a close beyond the band,
  the first close back inside it within 30 minutes; alert at that bar's end, live at alert + 5. A band side re-arms
  only after a close back across VWAP_t.
- **The side:** `revert` -- toward VWAP_t; `continue` -- away from it.
- **Axes:** anchor in {the regular session from the bar stamped 08:30; the trading day from 17:00}; b in {1, 2, 3};
  event in {`beyond`, `reject`}; side in {`revert`, `continue`}. **2 x 3 x 2 x 2 = 24 settings; x 6 brackets = 144
  variants.** Alerts 09:00 to 13:00 CT. A target "back to VWAP" is not a bracket here: the six brackets are the
  screen's, and the survey searches the trade's shape (section 7).
- **Bars read:** the anchor's bars stamped to alert - 1 (volume included).

### 6.4 `sweep` -- the failed breakout

- **The level:** `pd` (the prior regular session's high and low) or `on` (the overnight high and low, bars stamped
  17:00-08:29, frozen at 08:30), as `triggers.rl3_levels` computes them.
- **The event:** from 09:00, a bar trades beyond the level by at least one tick (the previous close inside), then,
  within W minutes of that bar, the first one-minute close back inside; alert at that close's bar end. Each level arms
  once a session. The event is known only at the close back inside, so **the entry is `market`, L = 5**.
- **The side:** `fade` -- back inside (a sell after a failed high sweep); `follow` -- with the sweep.
- **Axes:** level in {`pd`, `on`}; W in {5, 15} minutes; side in {`fade`, `follow`}. **2 x 2 x 2 = 8 settings; x 6
  brackets = 48 variants.** Alerts 09:00 to 13:00 CT.
- **Bars read:** the levels' windows; the day's bars stamped to alert - 1.

### 6.5 `p14` -- P-14's breakout timing, its own side

- **The rule:** `triggers.P14Breakout` as built (Stage 2's `brk30`: the first one-minute close above, or below, the
  previous completed 30-minute bar's high, or low, aligned from 17:00, each at most once per reference bar), events to
  14:00 CT; the side by `trigger_sides.trigger_side`.
- **The entries:** `market` (L = 5) and `limit` at the price at the alert (L = 5, T6), the library's two.
- **Axes:** side rule in {`with_breakout`, `against_breakout`}; entry in {`market`, `limit`}; span in {`day`: alerts
  08:55 to 14:00; `registered`: alerts 17:00 to 14:00, overnight admitted since H2's row E-231}. **2 x 2 x 2 = 8
  settings; x 6 brackets = 48 variants.**
- **Bars read:** the day's bars stamped to alert - 1 (the reference bar's and the event minute's).

### 6.6 `rl3` -- RL3's pre-session levels, both sides

- **The rule:** `triggers.RL3Tickets(kind, cutoff)` as built: tickets frozen from bars stamped at or before 08:29,
  live from 09:00, one-cancels-other within a kind, re-written after a window, cancelled at the cutoff; each level's
  side by `trigger_sides.trigger_side` with every level of the kind mapped to the variant's rule. **Entry `ticket`,
  latency-free.**
- **The cutoff:** RL3's own rule (`prereg/DRAFT_F-RL3_resting_levels.md` 7.2): the latest of 14:30, 14:00, ..., 10:00
  CT at which the variant passes K2 -- per variant and bracket, **on the choice years only**, before any outcome of
  direction is read.
- **Axes:** kind in {`on`, `pdc`, `rn100`} (`pd` is `pdhl`'s `ticket`, section 6.2); rule in {`fade`, `break`}.
  **3 x 2 = 6 settings; x 6 brackets = 36 variants.**
- **Bars read:** the bars stamped at or before 08:29 of the day; the prior day's regular session (`pdc`).

### 6.7 `gap` -- the opening gap, from the feature library

- **The trigger:** the library's `gap` = (the last close stamped at or before 08:29 - the prior regular close) /
  atr14, frozen at 08:30; an offer when |gap| is at least g. **Entry `scheduled`, latency-free:** the decision is
  known at 08:30 and the market order goes in at 09:00 (the first minute after the closed window), at least five
  minutes later. At most one trade a session.
- **The side:** `fill` -- toward the prior close; `extend` -- away from it.
- **Axes:** g in {0.25, 0.5}; side in {`fill`, `extend`}. **2 x 2 = 4 settings; x 6 brackets = 24 variants.**
- **Bars read:** the prior day's bars stamped to 14:59; the day's bars stamped to 08:29; atr14's 14 prior days.

### 6.8 `ext` -- the extension from the trailing hour's mean, from the feature library

- **The trigger:** the library's `ext_ma60` = (c - the mean close of the bars stamped t - 60 .. t - 1) / atr14, read at
  the library's five-minute alert marks from 09:30 to 13:00 CT; an offer when |ext_ma60| is at least x_q, **x_q its
  q-quantile over every choice-year mark in that span** (a feature's distribution, no outcome, computed at stage A
  and written in the freeze file); a side re-arms after |ext_ma60| falls below x_q. **Entry `market`, L = 5.**
- **The side:** `revert` -- against the extension; `continue` -- with it.
- **Axes:** q in {0.90, 0.97}; side in {`revert`, `continue`}. **2 x 2 = 4 settings; x 6 brackets = 24 variants.**
- **Bars read:** the day's bars stamped t - 61 .. t - 1; atr14's 14 prior days.

### 6.9 `vsurge` -- the volume surge, from the feature library

- **The trigger:** the library's `vol_5` (log of the last five minutes' volume over its time-of-day median of the 20
  prior days) at least v_q, **v_q its q-quantile over every choice-year mark from 09:00 to 13:00** (stage A, written
  in the freeze file), with `ret_5` not zero; its sign is the move's direction; a side re-arms after `vol_5` falls
  below v_q. **Entry `market`, L = 5.**
- **The side:** `with` -- the move's direction; `against` -- its opposite.
- **Axes:** q in {0.95, 0.99}; side in {`with`, `against`}. **2 x 2 = 4 settings; x 6 brackets = 24 variants.**
- **Bars read:** the day's bars stamped t - 5 .. t - 1; the same slots of the 20 prior days; atr14's 14 prior days.

### 6.10 The table

| category | axes and their levels | product | settings | variants | entry types (latency) | at most trades a session | builds on |
|---|---|---|---|---|---|---|---|
| `orb` | n {15, 30}; entry {market, ticket}; side {break, fade} | 2 x 2 x 2 | 8 | 48 | market (L = 5); ticket (latency-free) | 1 | new source |
| `pdhl` | entry {market, ticket}; side {break, fade} | 2 x 2 | 4 | 24 | market (L = 5); ticket (latency-free) | 2 | `rl3_levels`, `RL3Tickets` |
| `vwap` | anchor {session, day}; b {1, 2, 3}; event {beyond, reject}; side {revert, continue} | 2 x 3 x 2 x 2 | 24 | 144 | market (L = 5) | 5 | new source |
| `sweep` | level {pd, on}; W {5, 15}; side {fade, follow} | 2 x 2 x 2 | 8 | 48 | market (L = 5) | 2 | `rl3_levels` |
| `p14` | side {with, against}; entry {market, limit}; span {day, registered} | 2 x 2 x 2 | 8 | 48 | market, limit (L = 5) | 5 | `P14Breakout` |
| `rl3` | kind {on, pdc, rn100}; rule {fade, break} | 3 x 2 | 6 | 36 | ticket (latency-free) | 1 | `RL3Tickets` |
| `gap` | g {0.25, 0.5}; side {fill, extend} | 2 x 2 | 4 | 24 | scheduled (latency-free) | 1 | `features` |
| `ext` | q {0.90, 0.97}; side {revert, continue} | 2 x 2 | 4 | 24 | market (L = 5) | 5 | `features` |
| `vsurge` | q {0.95, 0.99}; side {with, against} | 2 x 2 | 4 | 24 | market (L = 5) | 5 | `features` |

Every setting is crossed with the same **6 brackets** (k {k_1, k_2} x w {1, 1.5, 2}, section 5). **The totals: 70
settings and m = 420 variants** with `orb`; **62 settings and m = 372** without it (section 2). Nine categories (eight
without `orb`). The trade ceilings are read from each rule and the book alone; how many trades each variant really
has is found without reading an outcome, at stage A, by counting each setting's admitted offers on the choice years
(section 11).

## 7. Parameters: fixed / searched / dropped (every one)

| parameter | what it is, in a phrase | fixed / searched / dropped | value or grid | source |
|---|---|---|---|---|
| the categories' axes and entries | the settings of each trigger | searched, on the choice years only | section 6's grids | declared here |
| the bracket's k | the stop's multiple of the trailing range | searched, on the choice years only | {k_1, k_2}, section 5's rule, values per session in the pinning row | Q-171 (E-211); Q-264's k\*(w) |
| the bracket's w | target over stop | searched, on the choice years only | {1, 1.5, 2} | the operator, 2026-12-07 |
| the choice-year thresholds x_q, v_q | the feature levels that trigger `ext` and `vsurge` | computed on the choice years at stage A, frozen in the freeze file | quantiles q of section 6 | a search-year reading, no outcome |
| RL3's cutoff | when unfilled tickets are cancelled | computed on the choice years at stage A, frozen | RL3 7.2's rule | `prereg/DRAFT_F-RL3_resting_levels.md` |
| L | alert to order | fixed by entry type | 5 for `market` and `limit`; latency-free for `ticket` and `scheduled` | E-202 (2)(c); the operator, 2026-12-07 |
| the target "back to VWAP" | a level target | dropped | -- | the survey searches the shape (Q-203b) |
| L = 3 and 2, the account policy | the survey's levers | dropped here | -- | the full survey's declaration |
| the accounts | the book's counting device | fixed | 5 in total | the operator's ruling, 2026-12-07 |
| the news windows | no entry or fill | fixed | 5 minutes either side of every scheduled release; the closed window | `tier1_news_window_bounds`; the lead's default |
| the size that matters | the edge the screen is asked to see | fixed | two points of win rate at every w: 0.02 x (1 + w) R per trade, 0.04 R at w = 1 (the 47 % against 45 % at one to one) | the operator, 2026-12-07 |
| the power target and the one-sided level | the confirmation's | fixed | 80 %; 0.025 / m | the brief; the operator's restructuring |
| supply line K1 | trades a year a variant needs | fixed | 100 in each choice year | declared (section 11) |
| N_fwd | the most categories going forward | fixed | 4 | the brief ("the top few") |

No fitted value enters a grid. Nothing is chosen on 2022-2023 or later.

## 8. The cells and the count

- **k_cells** = 70 x 6 = **420** (with `orb`); 62 x 6 = **372** (without) -- the settings of section 6.10's table
  (with `orb`: its 8, then 4, 24, 8, 8, 6, 4, 4 and 4) times the six brackets. Every variant is counted whether killed at stage A, not chosen at stage B, or
  read at stage C; every variant run is recorded in `results/variants.jsonl` (CHARTER 3.3 (f)), search years only.
- **The multiple-comparison count across triggers, brackets and entries** is m, the whole grid, as the operator ruled:
  the confirmation's bound is read at one-sided 0.025 / m for every pick, whatever number is carried.
- **No k.** The screen reads no held-out year, so it spends nothing of program U's budget; the k of NQ's one held-out
  test (k = 13 next) belongs to the held-out test's declaration.
- **The honesty sentence:** the search years were read before by Stage 2 (all of them, for P-14 and ORB1-ORB6) and by
  F-03 (2021-2023, for other questions); the confirmation is a screen inside the search years, not a test of the
  program; what decides a carried design is the held-out test and then the confirmation on unread data.

## 9. The statistic, day clustering, the choice rule and the confirmation rule

- **The trade's excess** e_i = r_i - r0_i: r_i its realised net R on the real path (the walker's `net_r`, its own
  side); r0_i **its zero-edge value**, the expected net R of the same bracket, fill and costs under the driftless
  first-exit odds -- the cost-aware oracle of the design-search template's section 5 (the loss barrier min(l, c -
  x_stop), p = L / (L + g), the 15:10 flatten at zero gross expectation), the same function the survey's redraw uses,
  read without a seed (its expectation, not a draw). At w, an excess of Delta R is a win rate Delta / (1 + w) above
  the bracket's fair odds 1 / (1 + w); the operator's two points are 0.02 x (1 + w) R.
- **Day clustering.** Trades of one session share its drift and range, so they are not independent. For a variant,
  with E_d the sum and n_d the count of its excesses in session d over D sessions: the mean excess is e_bar = sum E_d /
  sum n_d, and its standard error is the session-clustered ratio form, SE_s^2 = D / (D - 1) x sum (E_d - e_bar n_d)^2
  / (sum n_d)^2; the same with calendar weeks as clusters gives SE_w (for dependence across sessions). **SE is the
  larger of SE_s and SE_w.** **The effective count** n_eff = s^2 / SE^2, s^2 the trade-level variance of the excesses:
  the number of independent trades the reading is worth. A one-trade-a-session variant has n_eff near its trade count;
  a five-a-session variant less than five times its sessions.
- **The choice rule (stage B, choice years only).** In each category, among its variants -- every setting, entry and
  bracket -- passing K1 to K3 on the choice years, the variant with the largest **(e_bar - SE) / (1 + w)** is chosen
  (the one-standard-error lower bound in win-rate points, so brackets compare on one scale; ties: more trades, then
  the lower id in section 6's order). **One variant a category: its setting, its entry and its bracket together.** A
  category whose chosen variant has e_bar at or below zero carries nothing and closes here.
- **The freeze (section 16).** The picks -- each variant's id, rule, entry, k and w values per session, thresholds and
  cutoff -- are written to one freeze file, committed, and pinned by its sha256 in the lead's freeze row **before any
  2022-2023 outcome is read**. Nothing in it is changed after.
- **The confirmation rule (stage C, confirmation years only, read once).** A frozen pick **holds** when, on
  2022-2023: K1 to K3 hold in each year; and **LB = e_bar - z\* x SE > 0**, z\* the standard normal's 1 - 0.025 / m
  quantile (m = 420, or 372 without `orb`). A pick whose n_eff is below n_req(m, w) of section 10 is labelled
  **underpowered** beside its verdict; the label changes no verdict.
- **The size the bound bounds.** LB is a lower bound on the pick's mean excess on 2022-2023 at the screen's level. It
  is the most any later declaration may credit to the trigger as edge (section 13); the screen itself credits nothing.

## 10. Power before the pin: how the trades needed scale with the variants

**The arithmetic of the declared parameters** (one-sided level 0.025 / m, power 80 %, the size two points of win rate
at fair odds 1 / (1 + w), whose trade-level standard deviation is sqrt(w) R): **n_req(m, w) = (z_{1 - 0.025/m} +
z_{0.80})^2 x w / ((1 + w)^2 x 0.02^2)** independent trades; at w = 1 it is ((z_{1 - 0.025/m} + z_{0.80}) / 0.04)^2.
Held by `tests/test_ts_draft.py`, which recomputes every figure of this section from the formula.

| m (variants counted) | z_{1 - 0.025/m} | n_req at w = 1 | n_req at w = 1.5 | n_req at w = 2 | source |
|---|---|---|---|---|---|
| 1 | 1.960 | 4,906 | 4,710 | 4,361 | the known answer of `test_ts_draft` |
| 9 (one per category, if only the picks were counted) | 2.773 | 8,166 | 7,839 | 7,259 | the known answer of `test_ts_draft` |
| 372 (the grid without `orb`) | 3.818 | 13,572 | 13,029 | 12,064 | the known answer of `test_ts_draft` |
| 420 (the grid) | 3.848 | 13,746 | 13,196 | 12,219 | the known answer of `test_ts_draft` |

**How it scales:** n_req grows with (z_{1 - 0.025/m} + z_{0.80})^2, roughly with the logarithm of m: from 1 to 420
variants the trades needed rise by less than three times. **The grid's size is not what binds; the supply is.** A wider
target makes the two points slightly easier to see (fewer trades at w = 2), not enough to matter.

**The supply on 2022-2023, without a read.** About 250 trading sessions a year less the FOMC statement days gives
about 490 sessions (the exact count is the day calendar's, computed by the build from the calendar alone). A category
at one trade a session has at most about 490 trades; at five a session (the book's ceiling), at most about 2,440, and
fewer independent ones. **At w = 1, the minimum detectable excess at 80 % power, MDE = (z_{1 - 0.025/m} + z_{0.80}) /
sqrt(n_eff), in R (half of it in win-rate points), and the power at the size, Phi(0.04 sqrt(n_eff) - z_{1 - 0.025/m}):**

| n_eff | MDE at m = 1 | MDE at m = 9 | MDE at m = 420 | power at the size, m = 420 | source |
|---|---|---|---|---|---|
| 488 (one a session) | 0.1268 R | 0.1636 R | 0.2123 R | 0.0015 | the known answer of `test_ts_draft` |
| 976 (two a session, independent) | 0.0897 R | 0.1157 R | 0.1501 R | 0.0047 | the known answer of `test_ts_draft` |
| 2,440 (five a session, independent) | 0.0567 R | 0.0732 R | 0.0949 R | 0.0306 | the known answer of `test_ts_draft` |
| 4,880 (ten a session: beyond the book) | 0.0401 R | 0.0517 R | 0.0671 R | 0.1460 | the known answer of `test_ts_draft` |

**So no grid, however small, makes the operator's two points detectable on 2022-2023:** even one variant tested alone
would need about ten independent trades a session. At the grid's m the screen confirms an excess of about 0.095 R
(about five points of win rate) for a five-a-session category whose trades were independent, and about 0.21 R (about
eleven points) for a one-a-session category. This is a statement about the data's size, not about any trigger. Section
18 gives the options that change it; the declared rule is the operator's.

## 11. The stages and the kill rules

*Kill lines on supply, resolution and realised risk come before any outcome of direction. A killed variant is counted.*

- **Stage A (the choice years, before any excess is read):** the dependencies hold (refusing: section 16's
  refusals); each variant's thresholds and cutoff computed (sections 6.6, 6.8, 6.9); **each setting's admitted offers
  counted per session and year** -- the supply, from the bars and the calendar alone -- and from them each setting's
  expected trade ceiling on 2022-2023 (the choice years' offers a session times the confirmation years' calendar
  sessions, capped at five a session), written beside n_req(m, w); **K1** at least 100 trades in each choice year;
  **K2** the share of trades reaching the 15:10 flatten or a news flatten at most 5 % overall and in each choice year
  (D-212 (2) as D-308 (3) raised it); **K3** realised risk within 10 % of intended on at least 90 % of trades (D-308);
  the positive control (section 17) on record.
- **Stage B (choose on the choice years):** section 9's choice rule, one variant a category. **Kill B:** a category
  with no variant past K1 to K3, or whose chosen variant's e_bar is at or below zero, closes.
- **The freeze** (section 16): the picks pinned before stage C.
- **Stage C (confirm, the confirmation years, once):** run 2 reads only the frozen picks: K1 to K3 in each
  confirmation year, then LB. **Kill C:** LB at or below zero, or a K line failing -- the category is **removed**,
  "not held".

## 12. Reported beside, never deciding

Per variant, on each half's years it was read on, and per year and per volatility tercile (section 4): the trades;
the real win rate; the realised reward-to-risk (mean win over mean loss, in R); the expectancy per trade in R and in
dollars after costs (one MNQ, one NQ); e_bar, SE_s, SE_w, n_eff; the flatten share; the offers skipped while busy; the
stand-aside days by reason; the share of resting fills whose fill bar touched the stop (the fill-bar rule's reach).
**The single-account population** (each session's first taken trade only) with the same columns. **Each category's
table by entry type and by bracket** on the choice years, so a trigger paired with a poor bracket is visible beside its
best pairing. For each pick: the one-sided p-value at its LB's level, and the label "exposed" for `p14` and `orb`
(section 2). Nothing here decides; variants not frozen have no confirmation-year column.

## 13. What goes forward, and what a fail means

- **Forward:** every holding category's pick, in order of LB / (1 + w), best first, the first **N_fwd = 4**; each with
  its rule, its entry type and latency, its bracket (k, w), its thresholds and cutoff, its LB and its labels. The full
  survey's own declaration decides how they enter it (crossed with the routing and the per-phase reward-to-risk,
  Q-203b) and whether any edge is credited; **the most it may credit is LB** (section 9), read on 2022-2023, never a
  choice-year figure.
- **A fail removes the category:** a category that does not hold is removed from this screen; nothing of it is rerun,
  re-tuned, re-chosen or re-frozen on these years -- not another of its variants, not another bracket or entry. A new
  grid for the same mechanism is a new declaration citing this one, and it treats 2020-2023 as already read for that
  mechanism. **If no category holds, nothing goes forward** and the survey keeps `p14` and `rl3` as declared.
- **The screen removes nothing from the survey:** `p14` and `rl3` stay there whatever their rows here read.

## 14. Seeds -- by role

The screen itself draws nothing: the real path, no redraw, no bootstrap (its standard errors are closed-form), so it
needs no seed. **One role:** the build's synthetic tests (the positive control's driftless and drifted bars, the
shift-invariance test's random walk), its integer a fresh block the gatekeeper writes at the pin, found nowhere else
(the house search over every tree, ref and the vendored snapshot, written beside), with streams as children
`default_rng([seed, stream, i])` (E-171). No seed value is written in this draft.

## 15. The cost and the machine (E-333's gate, before any plan)

**The multiplier arithmetic.** Run 1: 70 settings x about 500 choice-year sessions, each setting-session one day's
offers (vectorised over at most 1,440 slots) and, per k (two), one book of at most five walks -- the three w of one k
read from one walk where the book takes the same trades (`walker.trade` takes several R at once), else one walk per
bracket, so at most 6 books a setting-session. Run 2: at most 9 frozen picks x about 490 sessions. **The guide:**
`results/f13_pilot_cost_r10.csv`'s `real:*` rows give per-unit seconds for a journey unit (a design over starts and
coin seeds), not for a trade, so they do not transfer; its `call,world` row's `peak_mb` gives the memory of one process
holding the search years' bars, which the screen's process will resemble. **The bound:** at a pessimistic one second
per setting-bracket-session, run 1 is 420 x 500 seconds, about 58 hours in one process, about 29 hours at two
workers (E-320 (4), unmeasured: at most 2); run 2 under an hour. **At two workers this fits under 48 hours; in one
process it does not** -- so the measurement below decides, before the pin.

**The measurement before the pin:** the build times a setting-session at its six brackets on synthetic bars (light),
and the lead's pinning row states the projected wall time at two workers. **The declared staged fallback, if that
projection exceeds 48 hours:** on the choice years only, run 1 first reads every setting at one bracket (k_1, w = 1),
then the six brackets of each category's best four settings by section 9's rule at that bracket; every variant read is
counted, and m stays the full grid's 420 (an upper bound), so the bound never loosens. The staged rule is used only if
the projection requires it, and the pinning row says which.

## 16. The run order, the freeze and the refusals

1. **Refusals first**, each refusing: this file pinned and unedited (`tests/test_declarations_fixed.py`); the walker's
   and the trigger library's identities on record (`identity/stage2_identity.py`'s covers; the walker's against Stage
   2's walks, feature-rules section 3); every new source's shift-invariance test passing; a clean checkout of a named
   commit (`scripts/run_clean.py`); the run lock held.
2. **Run 1** (the choice years only), under the reader's choice purpose, **confined to 2020-01-02 to 2021-12-31**: the
   reader refuses that purpose any session from 2022-01-03 on, so run 1 cannot compute a confirmation-year trade even
   by mistake. Stage A and stage B; it writes its result file and **the freeze file** (the picks, section 9).
3. **The freeze row** (the lead's): run 1's result file and the freeze file each by its sha256, committed.
4. **Run 2** (from a clean checkout of the freeze row's commit), under the reader's confirmation purpose, **confined to
   2022-01-03 to 2023-12-29 and granted only when the freeze row exists**: before it reads a bar the runner refuses
   unless (a) a row of `DECISIONS.md` carries the freeze file's path and sha256, (b) the freeze file at HEAD hashes to
   that sha256 and is unchanged in the working tree, and (c) the row's commit is an ancestor of HEAD (the reader's
   `go_row_present` form); and it refuses any variant not named in the freeze file. Stage C, once.
5. **The screen's row:** run 2's file by its sha256; the holding categories, the removed ones, and what goes forward.

Each run once, watched to its exit, its file written with its manifest (`extended.results.write_result`, `prereg_id`
this file's id, m, every parameter). A failed check stays on record and is diagnosed by the failure protocol, never
rerun until it passes.

## 17. The build and its tests (after the pin, before any reading)

- **New sources** in this repository's package (never `vendor/`): `orb` (if reopened), `pdhl`'s `market` entry,
  `vwap`, `sweep`, `gap`, `ext`, `vsurge`, each obeying `triggers.py`'s interface (offers with a moment and a level,
  no side), each with its side rule added to `trigger_sides.py`'s closed vocabulary and its latency cell to
  `lever_space.latency_cells` (`ticket` and `scheduled` latency-free); `p14` and `rl3` as built.
- **Each source's tests, written before its code:** the shift-invariance test (section 6); a hand-computed day per
  category on synthetic bars (its alert, level, side, entry and live slot); a `market` entry refused below L = 5 and a
  `ticket` refused when published less than five minutes before it can fill; the closed window and a news window
  refusing a live slot inside them; the book's five-account and one-position rules.
- **The positive control** (a check that can fail): on synthetic driftless random-walk bars, a variant's e_bar is
  inside its LB band at the declared level (size), and with a planted drift in the trigger's direction its LB is
  positive (power); a mutated r0 that drops the costs fails it.
- **The count:** the run's variant list equals section 6's grids crossed with the six brackets, id for id; a variant
  not in it refuses the run.
- **The freeze guards:** run 2 refuses with no freeze row, with a freeze file whose sha256 differs from the row's, with
  a variant not in the freeze file, and with a session outside 2022-01-03 to 2023-12-29; run 1 refuses any session
  after 2021-12-31; each refusal shown by a test on a synthetic tree.

## 18. The pin's conditions and the open questions (the lead's)

1. **The power of the operator's rule (section 10).** The operator's two points cannot be confirmed on 2022-2023 under
   any grid. The rule as declared confirms only large edges. **Options, the lead's to rule or to put to the
   operator:** (a) keep it (declared: strict, about five to eleven points detectable); (b) count at the confirmation
   only the picks (m = 9 or 8): valid, since 2022-2023 never informed the choice, the margin about a quarter smaller;
   (c) cross-fit -- choose on 2020-2021 and confirm on 2022-2023, then the reverse, and test each category's choice
   procedure on both out-of-sample halves together -- about twice the confirmation trades, at the cost that the final
   variant is chosen on all four years; (d) more years: NQ before 2020 (the free history the operator-intent audit
   names, item 15) is the only change that brings two points within reach; it is setup, not a purchase.
2. **`orb`** enters only on a row recording the operator's reopening of the branch Stage 2 D-281 closed (section 2).
3. **The edge's credit.** Under CHARTER 3.2 the survey redraws every outcome at driftless odds, so a trigger's edge
   earns nothing there; the screen's LB matters only if the full survey's declaration credits it (the operator-intent
   audit, item 2, option (i)). That is the survey's declaration, under the operator's choice.
4. **`tier1_news_window_bounds`** is cited from the lead's message; it is not in `config/rules_extended.yaml` at this
   text's base commit (5c3108b), where `tier1_news_events_restriction` reads `changed`. It is loaded only once in the
   record under its row.
5. **The membership event.** The full survey that takes these triggers must be Topstep's one member search of the NQ
   held-out test (the design-search template section 2: at most one per firm before the membership event); if F-13
   pins first as drafted, a second Topstep search would not be a member.
6. **The reader's purposes** for run 1 and run 2 are new, each confined to its half and run 2's gated on the freeze
   row: added to `extended/reader.py` under their row before the build reads a bar.
7. **The compute** (section 15): the pessimistic bound fits at two workers only; the build's timing decides, and the
   staged fallback is declared.
8. The red team's read; the gatekeeper's approval; the seed search at the pin.

## 19. Anything chosen after seeing results

*(Empty at the pin. Anything added after a reading is exploratory, reported apart, `exploratory=True` in its manifest,
and recorded in its own decision row -- never added to this file once pinned.)*

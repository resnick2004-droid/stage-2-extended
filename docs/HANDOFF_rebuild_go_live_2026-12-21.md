# Handoff: put the rebuild live, then test every firm

For the session that finishes the approved plan (E-461). The operator approved all six stages: do not ask between them.
Stop only for a payment or for opening the sealed 2024-2026 data. The plan is `ROADMAP.md`; the live checklist is
`pipeline-map.html`.

## What is waiting
Two copies hold the finished work, each on its own branch, staged but not committed:
- `%LOCALAPPDATA%\stage2-extended-wt\wt-rebuild`: the new instructions, notes and faster notes check.
- `%LOCALAPPDATA%\prop-fastlane-wt\rebuild`: the one shared test for every firm.

Both passed an independent review (2026-12-21). The shared test's full suite passes, its stored results are unchanged, and the
separate calculation agrees with it on both practice studies (Topstep and Take Profit Trader).

## Before anything goes live
The operator, 2026-12-21: all that matters for the move is that the work, finished or not, arrives as it is. So nothing is merged
before the move. Both copies travel as they are, with every file staged and nothing committed; go on from here on the new PC.
0. The move is restored: `git status` shows 37 changed files in the first copy and 35 in the second.
1. The Lucid version 3 run is finished and collected by the chat that owns it. `run.lock` is free.
2. The Campaign Studio chat has been told before any commit in `prop-fastlane` (it was closed on 2026-12-21; its pinned copies
   are separate folders and do not move).

## Put it live, in this order
1. **prop-fastlane.** Compare version 3's finished log with the shared search on every design both ran: 0 differences.
   Run `python -m pytest` and `python scripts/prove_unchanged.py --all`. Pin the hash of
   `research/DECL_shared_study_v1_2026-12-21.md`. Commit on `rebuild`, then merge to `master` (local only).
2. **This repository.** Merge what changed on `master` since `6544d17` into the notes: keep this copy's
   `docs/OPERATOR_COMMENTS.md` (private details removed) and add any newer comment to it. Commit with the full checks.
3. Run `python scripts/notes_tier.py --measure` in the background, then time one real note save: under 2 minutes is the
   finish line for an ordinary save. One that adds a decision row or a new file runs more tests and takes longer.
4. Close stages 1 to 3 in `prop-fastlane/plan/plan.json` and run `python scripts/plan_page.py`.

## Then stage 4, one firm at a time
`python scripts/firm.py <plan>`, `python scripts/second_opinion.py <folder> --changed-risk`, one result audit,
`python scripts/studio_export.py <folder>`. First Topstep, Take Profit Trader and Lucid, then the other five. Stage 5 is
`python scripts/combine.py`.

## Known limits, accepted
- Take Profit Trader's $1,000 daily loss limit has two readings and the results differ a lot. The strict one is used: a new
  account that loses $1,000 in a day has failed. The operator checks the wording on the firm's page before buying.
- Monthly purchase limits are counted in blocks of 21 trading days from the user's start, not calendar months.
- Practice results are trials of the software. No number from them is a finding. The separate calculation is also weak at
  practice size: run it again on every real study.

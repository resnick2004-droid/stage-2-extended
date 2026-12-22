# Handoff: audit the project's architecture for Opus 5.6

Written 2026-12-21 by the "Lucid step 2.1" chat for a new chat with no memory of it. That chat keeps Lucid 2.1.

## What the operator asked for (verbatim)
"Can you help refactor my project architecture for opus 5.6? Just do a global audit, what can produce better results, stay
on task, helpo me form my plan better, etc. also make this a handoff I do not want it done in this chat since it" (the
message ends there).

**Read as:** audit first and change nothing; then propose; then make only the changes the operator picks. Earlier the same
day, on prompts: "Only fix behavior that I confirm."

"Architecture" here means how the work is organised: instructions, memory, boards, agents, skills, hooks, chats and
gates. It does not mean the trading engine or the research method.

## When
- **Best on the new PC,** after the move is restored and checked.
- Reading and reporting can start sooner. **Edit nothing until** the move is restored and Lucid 2.1 v3 is collected
  (`ROADMAP.md`, or ask the operator): edits before that could be missed by the export or collide with that commit.

The memory folder and `docs/cleanup_2026-12-20/` are not in Git: if either is missing on the new PC, say so and ask.

## Scope
In: this repository, `C:\Users\resni\prop-fastlane`, Campaign Studio (2C), and the user-level Claude settings and memory
that affect them. Stage 2 and 2B: only what is still in use. Out, unless the operator adds them: Stage 3, Stage 4 and the
other SERP work.

## Three questions to answer
1. **Better results:** what in the setup causes wrong, slow or repeated work? Use real cases from `PROGRESS.md`,
   `docs/OPERATOR_COMMENTS.md`, `docs/reviews/` and `docs/audits/`, not general advice.
2. **Staying on task:** where did work drift from the goal, and what let it? Can a new chat find the goal, the current step
   and the next step quickly, and do the files agree?
3. **A better plan:** what does the operator need in order to see and change the plan? Draft a one-page plan in plain
   words: the goal, the current step and why it matters, the next decision that is theirs, what result would change the
   plan, and what is parked. Build it from `ROADMAP.md`. Say what it replaces, so it is not one more board to maintain.

## Leads already found (check each; none is a verdict)
| Lead | Where |
|---|---|
| Two rules conflict: updates must be "plain and short", and must also be the whole `ROADMAP.md` pasted verbatim | `CLAUDE.md` "Working with the operator"; E-384 (5) |
| Older orders still say to work "without asking"; E-457 now requires a yes for new tasks. A note at the top says the newer row governs, but the old text remains | `docs/ORCHESTRATION.md`, `DIRECTIVE.md` |
| The objective still names the bankroll stop as a fallback; the operator removed it for Lucid on 2026-12-21 | `CLAUDE.md` and `CHARTER.md` section 2; `docs/OPERATOR_COMMENTS.md` |
| The heavy-run skill says to start a run "in the background". A run started that way died when the chat restarted on 2026-12-21; the detached launch that worked is only in memory | `.claude/skills/run-lock/SKILL.md`; memory `current-state.md` |
| Current state is kept in several places: ROADMAP, STATUS, TASK_QUEUE, PROGRESS and memory `current-state.md` | repository root; the memory folder |
| `DECISIONS.md` is about 157,000 words, too long to read in a session. Is there a short index of the rows still in force? | `DECISIONS.md` |
| The last two records-only commits took about 80 minutes each; the project's own alarm is 10 minutes | E-384 (6)(c); `scripts/records_gate.py`; the pre-commit hook |
| `prereg-gatekeeper` is the longest agent file, about 5,200 words. How much of it does current work use? | `.claude/agents/` |
| Opus 5.6 runs at effort "high" and the general default is "xhigh"; Anthropic's guide says start at medium and compare. Scout and results-tracer are set to Sonnet, the other agents set no model | user-level `settings.json`; `.claude/agents/` |
| The operator uses one long chat for several topics and asked to keep them apart | this handoff |

## How to work
1. Read `CLAUDE.md`, `ROADMAP.md`, `docs/OPERATOR_COMMENTS.md` and the memory folder. Search `DECISIONS.md`; do not read it
   whole. Read the cleanup of 2026-12-20 (E-457 to E-459, `docs/cleanup_2026-12-20/`) so it is not repeated.
2. For the instruction files, use the `claude-api` skill's `prompt-audit`, including its list of what to keep.
3. Read https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-6. It says its
   patterns are for apps that call the API, that Claude Code does not need them added, and that prompts should change only
   where the behavior is seen. Its text for fewer check-ins also made the model follow some instructions less closely:
   do not add it here.
4. For each finding give: the evidence (file and line, or a dated case), what it costs, the smallest fix, the risk, and how
   to tell whether the fix worked. Drop anything without evidence.
5. Prefer deleting, merging or moving text to adding it. No new boards, agents or tools unless one replaces something.

## What to hand the operator
- **In chat:** one page in plain words. At most five changes, ranked, each with what gets better, the risk and the work
  involved, plus the draft one-page plan. The operator is not a programmer or a quant.
- **In a file:** the full findings and the proposed edits, at `docs/audits/opus56_architecture_<date>.md`.
- **Then stop and ask which changes to make.** Make those one at a time, each with its own check.

## Do not break
- Safeguards may be made clearer, never weaker: the sealed 2024-2026 years, no automated orders, no payments, `vendor/`
  read-only, licensed data never in Git, declarations fixed by hash, decision rows never edited, approval before new
  tasks. If one looks wasteful, report it and let the operator decide.
- Tests and scripts read `CLAUDE.md`, `ROADMAP.md` and other instruction files: search `tests/` and `scripts/` for a file's
  name before moving or renaming it. Never edit a pinned file under `prereg/`.
- This repository is public on GitHub: no private details, prices or passwords in any file.
- Warn the Campaign Studio chat before any commit in `prop-fastlane`.
- The infrastructure freeze (E-384 (3), E-455) was lifted only for the 2026-12-20 cleanup. The operator's request covers
  this audit; each change needs their yes. The audit must not hold up Lucid.

## Already asked, not answered
On 2026-12-21 the operator was asked which of these they have seen: updates that are hard to follow, too many questions,
wrong calculations, slowness or heavy usage. If they have not answered, ask that first: it decides what matters most.

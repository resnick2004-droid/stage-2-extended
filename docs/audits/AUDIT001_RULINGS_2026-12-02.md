# External audit 001 -- the rulings of 2026-12-02 (E-339, E-340)

The audit (read-only auditor session; report and register at `c:\Users\resni\OneDrive\Desktop\New Audit\`, outside
this repository) ran at eda7477. E-339 carries the operator's directive on B-002 (essentials), B-003 and B-004. This
note carries the rest: P4-10, the G-package agreed between the lead and the auditor, and the lead's rulings on the
operator's delegated items ("make the choices as you see best fit", the operator, 2026-12-02; the operator's two
inputs of G-12 set aside "for now").

## Already ruled out by the operator (the auditor's ACCEPTED)
A-001-P1-1, P1-2, P1-3, P5-2 (firm counterparty and enforcement risk, most of B-001); P3-1 (spread and cost realism).

## P4-10 (under E-207)
(a) `vendor/stage2/data` pinned on this device (`attrib +P /S /D`; every entry Pinned; the bars local); no byte
changed. Moving the data off OneDrive: not now (E-002's arrangement; every worktree's junction); revisit at a quiet
point with no run queued. (b) The Mac kept awake by its agent: `caffeinate -s` held for the whole of each run (Q-250),
so no Mac setting and no Mac chat is needed (the operator, 2026-12-02: no manual Mac steps). (c) Run checkouts pruned only when their outputs are collected into master; never
H4-B's (held, E-289), never a failed run's record (Q-255).

## The G-package (agreed with the auditor)
- **G-1 adopted:** each brief names its tier. FULL (red team, tolerance-zero identity, mutants): the deciding path
  (anything that changes a reading, a gate, a seed or the held-out lock) and any safeguard's own code (the price-level
  guard, hooks, run lock, clean-run guard, vendor integrity). LIGHT (unit tests and the merge checklist): tooling,
  monitoring, reports. The red team may raise a tier. FULL governs how a change to a safeguard is reviewed, not
  whether it may be proposed for slimming (G-2).
- **G-2 adopted (the operator's delegation):** the lead may list over-built safeguard layers with their cost in hours
  and what each protects, in one batch (Q-253); the operator rules on removals; an approved change is built and
  reviewed at FULL tier. Safeguards are never removed on the lead's word alone.
- **G-3 / P5-4 adopted for new declarations:** a short contract (hypothesis, pass line, search space, seeds by role,
  compute price, the code's spec file pinned by sha256), a soft budget near 30 KB plus annexes. F-13 is left as is.
- **G-4, the plain-words sheet only:** before Q-189 pins, the composite's dimensions are described to the operator
  in plain words, for information. No change to the measures or to the pinned W42-R2.
- **G-5, the three-firm link -- kept for now:** CHARTER 3.6 (c) / E-221 O-1 stay as they are. The link binds only when
  a Topstep finalist exists; the lead brings the operator one decision brief (dates; the statistical cost of each
  option, including Topstep spending NQ's held-out years alone) at that point, before any held-out declaration is
  drafted (Q-256). The safe default is the one already pinned.
- **G-6 adopted:** agent-worker concurrency follows memory (E-320 (4)'s rule extended to agents) within E-326's cap
  of two suite-running workers; DIRECTIVE's "several working at all times" softened to "as memory allows".
- **G-7 adopted, modified:** STATUS carries the days since the last decision-changing reading and the next reading
  with its planned date (computed by `scripts/status.py`, Q-251); a slip above 3 days is reported to the operator as
  one bottleneck line (E-207), not a full E-326 brief. This also answers P5-1.
- **G-8 adopted, modified:** a three-question pre-mortem (what most likely fails late; what it really costs; what
  would make the result useless) written by the lead in every pin row and every launch estimated above 8 hours; a
  scout only for pins.
- **G-9 adopted:** `LEAD_ORIENTATION.md` (two pages, regenerated at each handoff) is what a new lead reads first; the
  original brief and the bootstrap are read on need (CLAUDE.md amended by the operator's delegation); PROGRESS rotated
  monthly into `docs/archive/`; new decision rows short (a soft target near 2,000 characters), the detail in a linked
  note, the reasons kept in the row.
- **G-10 adopted, modified:** collection mechanics and test triage may go to a cheaper model; run watching is already
  scripts; the merge checklist's verdict stays with the lead; the red team, auditor and deciding-path builders stay on
  the strongest model.
- **G-11 adopted:** agents run pytest `-q --tb=line` with full tracebacks to a log; the hook prints a one-line verdict
  and a log path (output only, no check changed; Q-251); hand-back prose short, the detail in files, the seven parts
  kept.
- **G-12, set aside by the operator:** the counter (the operator's bankroll ceiling and sessions a week, given before
  Q-189 reads anything, as a feasibility flag beside W42-R2's pinned limits) stays available; without it the limits
  come from W42-R2 alone, as pinned. A sign-off after Q-189 is never used (a limit set after a result). This is also
  the ruling on P5-3: accepted as is, with G-4's sheet.
- **G-13 / B-005 (P3-2, P3-3, P3-4, P3-5, P2-6):** one "realistic human" stress arm (a whole session missed with
  probability q; late entries L + U(0, 5) minutes), reported beside and never deciding, run on F-13's finalists only,
  priced under E-333 when finalists exist (Q-254). The rest of B-005 stays parked.
- **G-14 adopted:** the handoff is a fixed template (open promises to the operator; runs in flight; unverified claims;
  pending cross-session items).

## Other findings
- **P5-5 adopted:** a declaration lint refuses a pin without a measured c and a total T within 48 hours or an E-326
  brief on record (Q-252).
- **P1-5 accepted as a known risk:** a better design may add little over the luck of the start day; F-13's coarse
  screen is the cheap test of it, and no stopping rule is added after the fact.
- **P2-8 adopted as wording:** F-13's draft describes its surrogate as a local search (folded into Q-246).
- **The auditor's build notes:** Q-246 keeps categorical and on/off toggles, now reported beside, out of the finalist
  order rule. The exchange with the auditor session is closed at the operator's wish; a re-audit happens only if the
operator asks for one.

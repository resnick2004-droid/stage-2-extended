# The gatekeeper's pin read of Q-297's draft (2026-12-12): REFUSED (timing), the text held

Read of `prereg/DRAFT_F-XX_combined_survey.md` at wt/wt-features a4ca293 (LF sha256
a6eafc88cc4da60a8799aa7819a47af089e2b55c54c1b4fdfd501c7d5318229f), by the prereg-gatekeeper agent, against
CHARTER 2-3, E-210 and prereg/TEMPLATE_design_search.md. Nothing changed, renamed or committed.

Machine check: `scripts/decl_lint.py --draft` exit 0 (0 errors, 2 warnings: `results/s1_range.csv` absent in the
worktree); `--pin --as prereg/F-16_combined_survey.md` exit 1, 7 errors, all pin edits (the F-XX placeholder and six
'this draft' phrases). Tests: test_declarations_fixed, test_design_search_template, test_combined_survey_draft: 118
passed.

## Findings

1. **Blocking (timing): the pin precedes the draft's own preconditions.** Section 14 step 2: "after the head's items
   1 to 19 hold, the lead's row pins the whole renamed file"; the head: "each landed and cited before the hash row, the
   pin refused until every one holds"; the template's step 2 refuses before the identities are on record. Only item 1
   (Q-297a's rates, 1d30db0) holds; items 2 to 19 are unbuilt (e.g. `extended/survey_screen.py:178` still refuses a
   per-phase table; no resolution-map re-run; no seed module; no identities on the built code; no bit-identity test).
2. **Blocking: the deciding-files line is incomplete by the draft's own statement** (lines 247-248, 75): the build's
   new modules join the line before the hash row; a line pinned now could never take them, and they would escape the
   go row's byte-identity check (identity-drift class).
3. **Blocking: a premature pin risks Topstep's one member hash row** (R-1; E-259): no go row, membership event or
   held-out read exists, so this hash row would be Topstep's only one; the text plans re-declaration "before its pin"
   if item 19 fails (lines 878-880, 920), and a second hash row before the membership event is refused, which would
   leave Topstep without a member in the held-out test.
4. Minor: the pin edits (the 7 lint errors), made at the pin.
5. Minor: departures still marked for the lead's ruling (m-3's closed window held; one stop band; setting 2; the
   schedule, k and band row; n-2's "its leaf"); the ruled departures to cite in the pinning row (E-412 (1), E-411 (8),
   E-410 (7)/(9), E-411 (1)).

Everything else checks against the gatekeeper's item list (market, firm, files in form; years as dates; ledger;
no k, k = 13 next at F-HT's row; E-258; the zero-edge convention verbatim; section 7's inputs by key; O-5 pass line,
intersection-union; a fresh seed block with roles; the count 48 + 6 = 54, 550 with F-14 and F-15; B, R, n, f-1 to f-5
answered; f-6 a note for the gate). Reported, not a refusal: NQ's held-back window was spent by Stage 2's P-05, P-06
and P-10 (D-107); a confirmation window for NQ's reserve is the operator's decision.

**Recommended path (A):** land items 2 to 19 with the identities on record as clean runs under run.lock, add the new
modules to the deciding-files line (a change: the red team checks its diff, the guard the closure), then re-submit;
the pin is then the rename to `prereg/F-16_combined_survey.md` plus the pin edits. Not a red-team BLOCK; it does not
count toward E-326's cycles. The F-number would be F-16.

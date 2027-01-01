---
trdd-id: JN3HVTX0
title: Run the practice cases of a forged plugin within 0.50 dollars
column: complete
status: archived
created: 2027-01-01T15:45:40+0100
updated: 2027-01-01T16:21:34+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: audit
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: none
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2027-01-01T15:45:40+0100
implementation-commits: [01001e4, 8587cb9]
---

# Run the practice cases of a forged plugin within 0.50 dollars

## Approval log

- 2027-01-01T15:45:40+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2027-01-01T16:21:34+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column dev).

## Decisions

USER, 2027-01-01, answers in a dialog: practice cases "Yes, up to $0.50 (Recommended)"; a book trial "No, stay with your earlier answer (Recommended)"; old worktrees "Keep the branches, remove folders (Recommended)" (a folder with uncommitted files is kept); later releases that only fix faults "Yes, fixes only (Recommended)".

## Acceptance

- [x] All practice cases of one forged plugin have run with a real model, and the result is written down
- [x] What they show to be wrong is fixed, and the fix is measured with the same phrases
- [x] The cost stays under 0.50 dollars, or the excess is told to the user

## Notes

Git expert, Haiku, one run each, 2027-01-01. Before: started 2 of 12 (17%), stayed out 8 of 8, tasks 4 of 4 with and without the plugin. E1, only the cases changed (10 turns, both ways counted): 3 of 12. E2, the same cases and one general sentence more in each description: 12 of 12, with the very part meant 10 of 12; stayed out 7 of 8, where the one is the agent taking a question on squashing commits, which is its field. Targets, set before E1: 80% and 80%. The sentences use no word of the phrases.
Sonnet on E2: 2 of 2 started, then the limit ended the run. One start of the agent cost about 0.14 dollars.
Cost: 0.056 + 0.012 + 0.014 (three repeats for the traces) + 0.062 + 0.082 + 0.282 = 0.5075 dollars, 0.0075 over what the user allowed: the eval looks at its limit only before each run. Told to the user.
The sentence of the trial said "before the first git command"; the rule for all fields says "before the first command". That wording, and an expert that the forger drafts by the new rule, have had no paid run.
Released as 0.5.2 from d3eeae6: 782 of 782 tests with both Pythons, CPV and history as reviewed before, GitHub run 53157049907 with all five jobs; the marketplace is at 0.5.2 and the plugin was installed from there into an empty home folder.

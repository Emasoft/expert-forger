---
trdd-id: KB4IDBSS
title: Cut pseudo shell and simulated work from the command examples
column: complete
status: archived
created: 2026-12-23T13:08:58+0100
updated: 2026-12-26T04:08:55+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T13:08:58+0100
priority: 3
implementation-commits: [8317630]
---

# Cut pseudo shell and simulated work from the command examples

## Problem
Severity low. Finding L7 of the second audit (bundled-skills.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

pseudo-shell and simulated work in command examples
- marketplace-considerations.md:18-60: `case "$(uname)"` in a command body is never executed. advanced-workflows.md:251-270: "Running validations in parallel... I will monitor all processes" with no command.

## Design
cut.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T13:08:58+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-26T02:45:14+0100 — column → dev by main-agent@expert-forger.
- 2026-12-26T02:45:19+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-26T04:08:55+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

By the report of the worker (2026-12-25): Cut the case "$(uname)" block and the parallel-validation example, and rewrote the other never-run shell in the same two files (marketplace-considerations.md, advanced-workflows.md) as prose. test_guides_a.Commands.test_no_distributed_command_carries_a_script_that_never_runs failed before and passes now.
It left open: I did not survey the other command-development references for the same pattern.
Repaired after an independent review: Reproduced: the extended test_guides_a.Commands test failed on advanced-workflows.md, starting at the 'Reading deployment state...' block. In that file the validation command now runs the three checks and reports PASS or FAIL from what each did. The initialize, test, execute, cleanup, rollback, checkpoint and feature-marker examples now say what to do, and claim success only if the step worked. Edit was added to allowed-tools of the two commands that now change the state file. The test now also rejects echo and rm lines and unproduced results in command blocks; it failed before and passes now.

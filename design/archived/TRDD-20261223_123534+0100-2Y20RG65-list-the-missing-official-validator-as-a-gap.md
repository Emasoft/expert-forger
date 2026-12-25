---
trdd-id: 2Y20RG65
title: List the missing official validator as a gap
column: complete
status: archived
created: 2026-12-23T12:35:34+0100
updated: 2026-12-25T11:49:39+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:35:34+0100
priority: 2
implementation-commits: [b41e012, 6781495]
---

# List the missing official validator as a gap

## Problem
Severity medium. Finding F35 of the second audit (digest-output.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

medium. `claude` CLI absent is not listed as a gap. validate.py (ok computation), audit.py:177
PATH without claude: `PASS ... claude plugin validate: UNAVAILABLE`, logged exit 0; gaps list only the scanner.

## Design
log the official validator as its own check.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:35:34+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-25T09:42:27+0100 — column → dev by main-agent@expert-forger.
- 2026-12-25T09:42:56+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-25T11:49:39+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

b41e012. With PATH=/usr/bin:/bin the audit named only the scanner before and names both now. The official validator is a check of its own in the log, in CHECK and in the last line of 'scan'. A finished run from before asks for check-plugin once more, because this result was never recorded.
6781495: for a plugin named as '.' the message of the validator lost every dot, because the path was cut out of it by its text.

---
trdd-id: 2Y20RG65
title: List the missing official validator as a gap
column: todo
status: tasked
created: 2026-12-23T12:35:34+0100
updated: 2026-12-23T12:35:34+0100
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
---

# List the missing official validator as a gap

## Problem
Severity medium. Finding F35 of the second audit (digest-output.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

medium. `claude` CLI absent is not listed as a gap. validate.py (ok computation), audit.py:177
PATH without claude: `PASS ... claude plugin validate: UNAVAILABLE`, logged exit 0; gaps list only the scanner.

## Design
log the official validator as its own check.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:35:34+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.

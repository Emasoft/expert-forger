---
trdd-id: Z86LC6A5
title: Block CHECK when the skill scanner finds a high severity problem
column: complete
status: archived
created: 2026-12-23T12:32:34+0100
updated: 2026-12-25T01:07:39+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:32:34+0100
priority: 1
implementation-commits: [a876e3b]
---

# Block CHECK when the skill scanner finds a high severity problem

## Problem
Severity high. Finding F18 of the second audit (digest-output.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

high. status marks CHECK done when the skill scanner failed. audit.py:125
Fake skill-scanner on PATH returning a critical finding, exit 1: `check-plugin` -> exit 1; `status` -> `[x] CHECK ... NEXT nothing: COMPLETE`.
Consequence: high-severity findings do not block completion.

## Design
include skill-scanner in `good`.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:32:34+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-25T00:03:56+0100 — column → dev by main-agent@expert-forger.
- 2026-12-25T00:04:10+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-25T01:07:39+0100 — COMPLETE by main-agent@expert-forger. No open finding on its code after the reviews of 2026-12-25.

## Result

a876e3b: CHECK needs the skill scanner to pass, or not to be installed. A finding, a timeout or no result keeps it open. Tried with made-up results of the scanner.

---
trdd-id: 0S5DURHE
title: Check the headings that a draft writer adds
column: complete
status: archived
created: 2026-12-25T04:20:15+0100
updated: 2026-12-25T09:44:27+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: none
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-25T04:20:15+0100
implementation-commits: [a96fbf3]
---

# Check the headings that a draft writer adds

## Problem
Found on 2026-12-25 beside TRDD-JN25MDP3. The draft check took every heading off a block before it looked at it. A heading that the writer added, such as '### Never restart' or '### Wait 45 minutes', was checked by no script and shown to no reader, and went into the agent file.

## Design
A heading that the skeleton does not hold stands above the block that follows it, in the check and on the sheet of the second reader. One with nothing below it needs a mark of its own.

## Acceptance
- [x] A false number in such a heading is refused, and the second reader sees the heading
- [x] The test fails without the fix and passes with it

## Approval log

- 2026-12-25T04:20:15+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-25T04:34:42+0100 — column → dev by main-agent@expert-forger.
- 2026-12-25T04:35:35+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-25T09:44:27+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

a96fbf3. The test fails on d74b26c and passes now. A block under a heading of the writer gets another id, so a review from before counts no longer for it.
Closed on 2026-12-25: the review of its last change named nothing in the code that is still open; the limits above stand.

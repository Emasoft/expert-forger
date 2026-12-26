---
trdd-id: 1UP66EZG
title: Do not count a shared setting name as the same matter
column: complete
status: archived
created: 2026-12-23T17:06:02+0100
updated: 2026-12-26T04:09:24+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T17:06:02+0100
priority: 2
implementation-commits: [1141940, 0b5532e, 5e26681]
---

# Do not count a shared setting name as the same matter

## Problem
`to_confirm` treats a community statement as settled when any firm statement shares a setting name. 'Set max_connections to 100 on a 4GB server' counts as settled by a rule on max_prepared_transactions.

## Design
After the merge, only the verdicts `same` and `overruled` settle a statement; `apart` leaves it unconfirmed and in the audit count. Before the merge the match stays a hint.

## Acceptance
- [x] The example above is listed as unconfirmed after an `apart` verdict
- [x] AUDIT.md counts statements by verdict

## Approval log

- 2026-12-23T17:06:02+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-26T02:14:23+0100 — column → dev by main-agent@expert-forger.
- 2026-12-26T02:14:28+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-26T04:09:24+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

By the report of the worker (2026-12-25): Reproduced: a community statement with an 'apart' or 'partly' verdict still counted as confirmed. to_confirm now settles it only on 'same' or 'overruled' once the merger has given a verdict; before that the match stays a hint. test_text.SharedSetting failed before and passes; test_digest.Merge, Partly and Progress pass. Effect: after a merge, status asks again for an official page or a reason for such statements.
It left open: Acceptance 2, AUDIT.md counting statements by verdict, is not done: audit.py is not my file. The lines to add are in docs and are untested.
Correction: AUDIT.md counts the statements by verdict since 0b5532e, with a test in 5e26681.

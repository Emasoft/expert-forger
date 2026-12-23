---
trdd-id: 1UP66EZG
title: Do not count a shared setting name as the same matter
column: todo
status: tasked
created: 2026-12-23T17:06:02+0100
updated: 2026-12-23T17:06:02+0100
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
---

# Do not count a shared setting name as the same matter

## Problem
`to_confirm` treats a community statement as settled when any firm statement shares a setting name. 'Set max_connections to 100 on a 4GB server' counts as settled by a rule on max_prepared_transactions.

## Design
After the merge, only the verdicts `same` and `overruled` settle a statement; `apart` leaves it unconfirmed and in the audit count. Before the merge the match stays a hint.

## Acceptance
- [ ] The example above is listed as unconfirmed after an `apart` verdict
- [ ] AUDIT.md counts statements by verdict

## Approval log

- 2026-12-23T17:06:02+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.

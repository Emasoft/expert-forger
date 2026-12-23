---
trdd-id: 7C4UR08S
title: Speed up the search for conflicts in large topics
column: todo
status: tasked
created: 2026-12-23T17:06:08+0100
updated: 2026-12-23T17:06:08+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T17:06:08+0100
priority: 3
---

# Speed up the search for conflicts in large topics

## Problem
On random texts and a loaded machine, `conflicts` took 10 to 13 s for 3,000 statements in one topic, `counterparts` about 9 s. `status` can run the second one twice.

## Design
Skip pairs without a shared setting or word by an index; keep the result of one run in the workspace, bound to the hash of the statements.

## Acceptance
- [ ] `status` on 3,000 statements in one topic takes under 5 s on an idle machine
- [ ] Same pairs as before on the trial

## Approval log

- 2026-12-23T17:06:08+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.

---
trdd-id: ISDU5HJ2
title: Keep digested chunks when the scope changes
column: todo
status: tasked
created: 2026-12-23T12:56:27+0100
updated: 2026-12-23T12:56:27+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: feature
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:56:27+0100
priority: 2
---

# Keep digested chunks when the scope changes

## Problem
`packets` removes a whole packet when one of its chunks leaves the scope, and digests the remaining chunks again. The router promises that finished packets are never digested twice.

## Design
Keep results per chunk. Only chunks without a result go into new packets. Remove old `kept/` files.

## Acceptance
- [ ] Removing one chunk from the scope causes no new digest work
- [ ] Test on a packet with one removed chunk

## Approval log

- 2026-12-23T12:56:27+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.

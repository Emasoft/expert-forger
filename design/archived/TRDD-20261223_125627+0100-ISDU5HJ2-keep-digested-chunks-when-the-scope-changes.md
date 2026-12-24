---
trdd-id: ISDU5HJ2
title: Keep digested chunks when the scope changes
column: complete
status: archived
created: 2026-12-23T12:56:27+0100
updated: 2026-12-24T19:48:10+0100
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
implementation-commits: [2d86519]
---

# Keep digested chunks when the scope changes

## Problem
`packets` removes a whole packet when one of its chunks leaves the scope, and digests the remaining chunks again. The router promises that finished packets are never digested twice.
Measured on 2026-12-24 on a copy of the finished SQLite run: one changed section of 74, and 9785 of 29788 tokens go to the workers again, with the statements of 20 unchanged sections. Since TRDD-PK1A0GB3 a source can be read again, so this now also happens without scope.

## Design
Keep results per chunk. Only chunks without a result go into new packets. Remove old `kept/` files.

## Acceptance
- [x] Removing one chunk from the scope causes no new digest work
- [x] Test on a packet with one removed chunk

## Approval log

- 2026-12-23T12:56:27+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-24T18:55:40+0100 — column → dev by main-agent@expert-forger.
- 2026-12-24T18:56:28+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-24T19:48:10+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

2d86519: a finished packet keeps the results of its other chunks, and the lines of a chunk that left. Measured on a copy of the finished SQLite run: 698 tokens of text to digest for one changed section, 9785 before. A section digested only for what differs from another is digested in full when that one goes. Lists in kept/ go with their packet.
Limits, after the review: 9785 comes from an earlier run and was not shown to use the same section, so the two figures are no exact comparison. An unchanged section still goes to the workers again when its file is renamed, or when the first of two sources that both hold it is removed, because the id of a chunk is made of source, file and text.

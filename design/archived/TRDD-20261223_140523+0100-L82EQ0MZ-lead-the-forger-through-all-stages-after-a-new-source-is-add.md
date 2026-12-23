---
trdd-id: L82EQ0MZ
title: Lead the forger through all stages after a new source is added
column: complete
status: archived
created: 2026-12-23T14:05:23+0100
updated: 2026-12-23T14:59:22+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T14:05:23+0100
priority: 0
implementation-commits: [829ba88]
---

# Lead the forger through all stages after a new source is added

## Problem
`status` names SOURCES as long as an old `questions.tsv` holds an open core question. After a new source was added it still says SOURCES, so INGEST, PACKETS, DIGEST, TOPICS and MERGE are never named. The loop then ends after three rounds with the question dropped. Introduced by 7738366, found in review.

## Design
Belongs to H3DMLHDZ: an open question asks for sources only while no source was added after its verdict.

## Acceptance
- [x] A test walks from an open question through every stage back to a new verdict

## Approval log

- 2026-12-23T14:05:23+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-23T14:51:09+0100 — column → dev by main-agent@expert-forger.
- 2026-12-23T14:59:22+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column dev).

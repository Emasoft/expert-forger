---
trdd-id: 8RA9B4H9
title: Compare the shipped references with the merged topics
column: ai_review
status: tasked
created: 2026-12-23T12:56:23+0100
updated: 2026-12-25T01:02:14+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: feature
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:56:23+0100
priority: 1
implementation-commits: [030cf44]
---

# Compare the shipped references with the merged topics

## Problem
Hand edits in `out/` bypass every evidence check, and `assemble` keeps them.

## Design
`check-plugin` compares each shipped reference with its merged topic without marks. A difference must be moved to the merged file or accepted with a recorded reason.

## Acceptance
- [x] An edited reference fails check-plugin
- [x] AUDIT.md lists accepted differences

## Approval log

- 2026-12-23T12:56:23+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-25T01:01:52+0100 — column → dev by main-agent@expert-forger.
- 2026-12-25T01:02:14+0100 — column → ai_review by main-agent@expert-forger.

## Result

An edited reference failed check-draft, and so check-plugin, already before this card. 030cf44: the audit lists generated files that were edited by hand and files that no step of the run wrote. Decision: a difference in a reference cannot be accepted with a reason, as the design had it. It must go into merged/, where its evidence is checked.

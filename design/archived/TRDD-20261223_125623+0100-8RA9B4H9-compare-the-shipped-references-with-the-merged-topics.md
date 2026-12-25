---
trdd-id: 8RA9B4H9
title: Compare the shipped references with the merged topics
column: complete
status: archived
created: 2026-12-23T12:56:23+0100
updated: 2026-12-25T02:51:25+0100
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
implementation-commits: [030cf44, fa04040]
---

# Compare the shipped references with the merged topics

## Problem
Hand edits in `out/` bypass every evidence check, and `assemble` keeps them.

## Design
`check-plugin` compares each shipped reference with its merged topic without marks. A difference must be moved to the merged file or accepted with a recorded reason.

## Acceptance
- [x] An edited reference fails check-plugin
- [x] AUDIT.md lists generated files that were edited by hand and files that the run did not generate (instead of accepted differences, which are not possible by decision, see Result)

## Approval log

- 2026-12-23T12:56:23+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-25T01:01:52+0100 — column → dev by main-agent@expert-forger.
- 2026-12-25T01:02:14+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-25T02:51:25+0100 — COMPLETE by main-agent@expert-forger. No open finding on its code after the review of 2026-12-25.

## Result

An edited reference failed check-draft, and so check-plugin, already before this card. 030cf44: the audit lists generated files that were edited by hand and files that no step of the run wrote. Decision: a difference in a reference cannot be accepted with a reason, as the design had it. It must go into merged/, where its evidence is checked.
fa04040, after the review: a file counts as edited by hand only when it differs from what assemble wrote last. Before, a changed plan was enough.
The review of fa04040 had no finding.

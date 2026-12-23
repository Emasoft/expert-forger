---
trdd-id: OB59I291
title: Track unanswered map questions as gaps and stop calling the run complete in silence
column: complete
status: archived
created: 2026-12-23T11:49:32+0100
updated: 2026-12-23T13:41:40+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T11:49:32+0100
priority: 0
implementation-commits: [7738366]
---

# Track unanswered map questions as gaps and stop calling the run complete in silence

## Problem
Mergers write `## Not covered` lists. No code reads them: `audit()` never opens the merged text, and `status` prints COMPLETE.
Evidence: four trial topics have such a list, two of them core (vacuum: tuning defaults and bloat measurement; query-plans: how to fix a wrong estimate), plus configuration ("Which settings matter first") and locking. `AUDIT.md` mentions none. `topics` stops only when a core topic has no statement at all, so one weak statement hides a hole. `scope` can also remove what a mapped topic needs: the trial excluded `lock-` files although `locking` is in the map.

## Design
Give each map question an id. The merger states per question: answered (with statement ids) or not covered. `check-merge` verifies that every question has a verdict. `topics` and `status` show open questions; an open core question sends the run back to SOURCES within the loop limit; what stays open goes to `AUDIT.md` and to the Limits section of the expert, so it can say what it does not know. `scope` warns when a pattern removes headings that match a mapped topic.

## Acceptance
- [x] Every map question is answered or listed as open in AUDIT.md
- [x] An open core question makes status name SOURCES as next step until loops are spent
- [x] The forged agent lists its open questions as limits
- [x] scope warns on a pattern that touches a mapped topic

## Approval log

- 2026-12-23T11:49:32+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-23T13:41:40+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column dev).

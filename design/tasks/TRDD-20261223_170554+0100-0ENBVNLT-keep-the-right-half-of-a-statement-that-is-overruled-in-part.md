---
trdd-id: 0ENBVNLT
title: Keep the right half of a statement that is overruled in part
column: dev
status: tasked
created: 2026-12-23T17:05:54+0100
updated: 2026-12-24T03:25:50+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T17:05:54+0100
priority: 1
---

# Keep the right half of a statement that is overruled in part

## Problem
In the trial merge the statement ae0bb35b3 (session mode is needed for prepared statements and for temp tables) was dropped whole, because an official statement refutes the first half. The second half was right and is now missing from the expert as advice.

## Design
A verdict `partly`: the merger cites the statement for the half that stands and says which half fell. Digest rules already ask for one idea per statement; the verifier splits such statements.

## Acceptance
- [ ] A partly overruled statement leaves its correct half in the text
- [ ] check-merge accepts `partly` only with the refuted part named

## Approval log

- 2026-12-23T17:05:54+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-24T03:25:50+0100 — column → dev by main-agent@expert-forger.

## Notes

- 2026-12-24: a second real case, SQLite trial: "a composite index helps only when the query filters on a leading prefix of its columns" was dropped as overruled. A statement on sorting contradicts "only"; the rest is right and the expert now lacks it. Since TRDD-SXB62QZI a second reader checks each drop, but it accepts such a reason, because the contradiction is real.

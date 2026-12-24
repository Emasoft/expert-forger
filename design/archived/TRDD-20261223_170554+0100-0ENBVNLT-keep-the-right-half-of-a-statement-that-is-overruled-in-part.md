---
trdd-id: 0ENBVNLT
title: Keep the right half of a statement that is overruled in part
column: complete
status: archived
created: 2026-12-23T17:05:54+0100
updated: 2026-12-24T10:47:46+0100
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
- [x] A partly overruled statement leaves its correct half in the text
- [x] check-merge accepts `partly` only with the refuted part named

## Approval log

- 2026-12-23T17:05:54+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-24T03:25:50+0100 — column → dev by main-agent@expert-forger.
- 2026-12-24T10:47:46+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column dev).

## Notes

- 2026-12-24: a second real case, SQLite trial: "a composite index helps only when the query filters on a leading prefix of its columns" was dropped as overruled. A statement on sorting contradicts "only"; the rest is right and the expert now lacks it. Since TRDD-SXB62QZI a second reader checks each drop, but it accepts such a reason, because the contradiction is real.
- 2026-12-24: tried with stand-in workers on short statements written for the test. Mergers (sonnet): 6 of 6 cuts right; 2 of these on a field that the instructions do not mention, 2 on a case that they described at that time. Readers (haiku): planted wrong cuts caught 4 of 4 before the last change of their text; refuted words said again in other words caught 2 of 2 in one run. One right cut was refused, because the better statement holds only from version 1.21 on. No forge has used `partly` yet.

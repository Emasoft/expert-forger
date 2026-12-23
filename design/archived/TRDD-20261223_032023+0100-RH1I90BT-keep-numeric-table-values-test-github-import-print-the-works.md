---
trdd-id: RH1I90BT
title: Keep numeric table values, test GitHub import, print the workspace in next steps
column: complete
status: archived
created: 2026-12-23T03:20:23+0100
updated: 2026-12-23T03:25:12+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T03:20:23+0100
implementation-commits: [5bd53b6]
---

# Keep numeric table values, test GitHub import, print the workspace in next steps

## Problem
Found by review of TRDD-0B525L5L and TRDD-DEYY0CXF.
- A page-edge line made only of digits or of the letters i, v, x, l, c is deleted as a page number, uncounted: a table value such as 8192 is lost silently.
- In a short PDF a line on 4 pages is enough to count as a header.
- add-github and discover-github have no automated test.
- status with -w prints a next command without the workspace, which fails when several exist.

## Acceptance
- [x] A number is removed only if it follows the page count of its neighbours, and removals are counted, by test
- [x] In a document of 10 pages a line on 4 pages stays, by test
- [x] add-github: hooks and symlinks off, commit, date and licence recorded, bad paths refused, by test with a local repository
- [x] discover-github groups copies and relaxes the query, by test with a stub
- [x] NEXT lines carry the workspace, by test

## Approval log

- 2026-12-23T03:20:23+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-23T03:25:12+0100 — COMPLETE by main-agent@expert-forger. all criteria tested.

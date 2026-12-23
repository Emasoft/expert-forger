---
trdd-id: VCA1AXOK
title: Never report COMPLETE while a source is not digested
column: complete
status: archived
created: 2026-12-23T12:31:27+0100
updated: 2026-12-23T14:59:33+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:31:27+0100
priority: 0
npt: []
implementation-commits: [829ba88]
---

# Never report COMPLETE while a source is not digested

## Problem
Severity critical. Finding F03 of the second audit (digest-output.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

critical. Source added after digest is never digested; status says COMPLETE. audit.py:120-121
`CLI add new.md`; `CLI ingest` (chunks 2, packets cover 1); `CLI status` -> all `[x]`, `NEXT nothing: COMPLETE`; `check-atoms` -> exit 0; `audit` writes `Sources used 2`, `Files read 2 of 2; chunks 2`, no gap.
Consequence: user believes the new book is in the expert; AUDIT.md says it was used.
The main agent repeated the reproduction on 2026-12-23 with the same result.

## Design
PACKETS done only if every in_scope() chunk id is in some packet; check_atoms fails on uncovered chunks; AUDIT reports them.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:31:27+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-23T14:51:12+0100 — column → dev by main-agent@expert-forger.
- 2026-12-23T14:59:33+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column dev).

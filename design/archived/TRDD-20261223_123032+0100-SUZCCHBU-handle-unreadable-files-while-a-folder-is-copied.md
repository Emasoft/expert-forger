---
trdd-id: SUZCCHBU
title: Handle unreadable files while a folder is copied
column: complete
status: archived
created: 2026-12-23T12:30:32+0100
updated: 2026-12-24T21:38:35+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:30:32+0100
priority: 2
implementation-commits: [a43dc5a, cc214f9]
---

# Handle unreadable files while a folder is copied

## Problem
Severity medium. Finding M12 of the second audit (ingest.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED sources.py:97-122 - copy errors crash and leave orphans
chmod 000 file in a folder; CLI add -> PermissionError traceback, exit 1; partial sources/<sid>/ left, not registered.

## Design
per-file try, add to `skipped`; CLI maps OSError to exit 2.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:30:32+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-24T20:27:23+0100 — column → dev by main-agent@expert-forger.
- 2026-12-24T20:27:43+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-24T21:38:35+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

a43dc5a: files and folders that cannot be read are named under left out; a single file is refused in one line; the command ends with 2 on errors of the system.
cc214f9, after the review: a skill whose own file cannot be read has an unknown licence. Since a43dc5a it took the one of the folder above.
Closed after the review, which asked for no change to cc214f9.

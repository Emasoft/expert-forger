---
trdd-id: PK1A0GB3
title: Let a skipped, changed or relicensed source be added again
column: complete
status: archived
created: 2026-12-23T12:29:25+0100
updated: 2026-12-24T17:00:39+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:29:25+0100
priority: 1
implementation-commits: [7b26d33, 1608fcf, 365ca7e]
---

# Let a skipped, changed or relicensed source be added again

## Problem
Severity high. Finding H9 of the second audit (ingest.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED sources.py:141-148,376-378 - skip / forbidden licence / already-added block re-add
- CLI `skip <abs file> login` then `add <same> --license MIT` -> `sbf35e3 is already in the corpus`, exit 0, not added.
- `add b.md --license no-AI` then `--license MIT` -> `already in the corpus`.
- changed file re-added -> `already in the corpus`, new content never read, no hint.
- add-github without --path: upstream new commit -> `already in the corpus (https://github.com/owner/multi)` (origin lacks commit, unlike --path).
- `skip` on an added source writes a second row with same sid (`sources` shows both).

## Design
skip rows must not block add; re-add of a real source refreshes the copy (or says "remove <sid> first").

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:29:25+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-24T15:44:32+0100 — column → dev by main-agent@expert-forger.
- 2026-12-24T16:02:36+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-24T17:00:39+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

2026-12-24: a second add reads the source afresh under its old id. A skipped source, a new licence, a changed file and a newer commit all count; the output says which files changed and which earlier words of the user still hold. Trust ends when the text changes. A licence that now forbids the use removes the copy. skip refuses a source that is in the corpus and replaces an older reason.
Tried on a copy of the finished SQLite run: one page of one source changed, 73 of 74 sections kept their ids. But packets then wanted a whole packet again, 9785 tokens for one changed section: that is TRDD-ISDU5HJ2, and the skill forge-source says so.
Five new tests fail on the old code; 19 of 21 broken variants are caught, the other two change nothing that can happen. Left: an add with another --origin than before counts as another source, and --include is not remembered.
After the review, 1608fcf: lists without the field given keep all their values on a second add. If the source itself states a stricter licence than the one kept, the output warns; it does not change the licence by itself.
365ca7e: running the five cases of this card through the command showed one more fault, from 1608fcf: what nobody had said was kept too, such as the date of the first commit. Fixed, with a test (ea6cfff). All five cases give the right result now.

---
trdd-id: PK1A0GB3
title: Let a skipped, changed or relicensed source be added again
column: todo
status: tasked
created: 2026-12-23T12:29:25+0100
updated: 2026-12-23T12:29:25+0100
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
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:29:25+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.

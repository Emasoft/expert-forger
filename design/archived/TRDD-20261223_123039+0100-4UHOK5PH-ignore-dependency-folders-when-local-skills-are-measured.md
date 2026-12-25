---
trdd-id: 4UHOK5PH
title: Ignore dependency folders when local skills are measured
column: complete
status: archived
created: 2026-12-23T12:30:39+0100
updated: 2026-12-25T09:43:13+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:30:39+0100
priority: 2
implementation-commits: [9c9295e, f290b95]
---

# Ignore dependency folders when local skills are measured

## Problem
Severity medium. Finding M14 of the second audit (ingest.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED sources.py:284 - discover-local token count includes node_modules
Skill with 4 MB node_modules/big.js -> tokens 1000010 (real ~10); also walks it (slow).

## Design
prune SKIP_DIRS.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:30:39+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-25T05:11:08+0100 — column → dev by main-agent@expert-forger.
- 2026-12-25T05:11:22+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-25T09:43:13+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

9c9295e. The size counts the folders that add copies and the types that ingest reads, so images no longer count either. Books count by the size of the file, which says little about their text. The count still stops after 2,000 entries and then says 'over'.
f290b95: build output beside a project file is left out without a look, because the question whether it holds a skill walked all of it. A skill inside such a folder is then missing from the size.
Closed on 2026-12-25: the review of its last change named nothing in the code that is still open; the limits above stand.

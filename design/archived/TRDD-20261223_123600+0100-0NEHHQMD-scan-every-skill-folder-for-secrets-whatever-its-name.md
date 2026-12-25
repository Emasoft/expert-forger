---
trdd-id: 0NEHHQMD
title: Scan every skill folder for secrets whatever its name
column: complete
status: archived
created: 2026-12-23T12:36:00+0100
updated: 2026-12-25T12:54:04+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:36:00+0100
priority: 2
implementation-commits: [bfeb5f5, 9cf05e6]
---

# Scan every skill folder for secrets whatever its name

## Problem
Severity medium. Finding F38 of the second audit (digest-output.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

medium. Secret/junk scan skips any folder named `forge`, `.claude`, `.janitor` or `*_dev` at any depth. validate.py:205
skills/forge/SKILL.md holding an AKIA key -> `validate --strict` PASS; same key in skills/do-it/x.md -> ERROR.

## Design
skip only top-level workspace folders.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:36:00+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-25T12:47:07+0100 — column → dev by main-agent@expert-forger.
- 2026-12-25T12:47:25+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-25T12:54:04+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

Already fixed by bfeb5f5 before this card was opened for work: a folder is skipped only at the top. The test of that commit looked for a home folder, not for a key; 9cf05e6 adds the key, and the test fails when the old condition is put back. Tried with a key in folders called forge, .claude, .janitor and *_dev inside skills. No text spoke of the skipping, so none had to change.
Reviewed on 2026-12-25 after its last code change: nothing found in it.

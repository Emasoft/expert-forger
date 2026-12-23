---
trdd-id: DVBDN7CL
title: Keep DIGEST open until verifier drops are applied
column: complete
status: archived
created: 2026-12-23T12:33:44+0100
updated: 2026-12-23T14:59:53+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:33:44+0100
priority: 2
npt: []
implementation-commits: [829ba88]
---

# Keep DIGEST open until verifier drops are applied

## Problem
Severity medium. Finding F26 of the second audit (digest-output.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

medium. Verifier drop not applied, stages show done. audit.py:121-123
Add p001.verify.jsonl dropping A; do not rerun check-atoms; `topics`; `status` -> COMPLETE; A still in atoms.jsonl.

## Design
DIGEST done only if the in-memory result of check_atoms(save=False) equals atoms.jsonl.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:33:44+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-23T14:52:08+0100 — column → dev by main-agent@expert-forger.
- 2026-12-23T14:59:53+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column dev).

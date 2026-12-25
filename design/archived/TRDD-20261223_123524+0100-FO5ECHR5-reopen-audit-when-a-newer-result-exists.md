---
trdd-id: FO5ECHR5
title: Reopen AUDIT when a newer result exists
column: complete
status: archived
created: 2026-12-23T12:35:24+0100
updated: 2026-12-25T01:07:55+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:35:24+0100
priority: 2
npt: []
implementation-commits: [ad8ad43, 184ecad]
---

# Reopen AUDIT when a newer result exists

## Problem
Severity medium. Finding F34 of the second audit (digest-output.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

medium. Stale AUDIT.md counts as done. audit.py:127
Change grades, `exam-score` (new result), `status` -> `[x] AUDIT`, COMPLETE; AUDIT.md still shows old `baseline 33%; gain +67%`. Same after a later FAILED score: AUDIT keeps the old PASS.
Second case (2026-12-23): `exam-sheet` removes the exam cases from the plugin, but the old AUDIT.md still names the command that runs them, and `status` shows AUDIT done.

## Design
AUDIT done only if newer than checks.jsonl and the plugin.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:35:24+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-25T00:03:21+0100 — column → dev by main-agent@expert-forger.
- 2026-12-25T00:03:36+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-25T01:07:55+0100 — COMPLETE by main-agent@expert-forger. No open finding on its code after the reviews of 2026-12-25.

## Result

ad8ad43, by TRDD-H3DMLHDZ: AUDIT opens again when a result, the exam history, the exam cases or AUDIT.md itself differ from what the audit was made from. A check that ran again and said the same opens nothing.
184ecad, after the review: a source that is given up after the audit opens it again, also when all checks say the same as before.

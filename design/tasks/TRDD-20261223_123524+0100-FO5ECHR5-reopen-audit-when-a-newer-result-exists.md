---
trdd-id: FO5ECHR5
title: Reopen AUDIT when a newer result exists
column: todo
status: tasked
created: 2026-12-23T12:35:24+0100
updated: 2026-12-23T17:37:01+0100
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
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:35:24+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.

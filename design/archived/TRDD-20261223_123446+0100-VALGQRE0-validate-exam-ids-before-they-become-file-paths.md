---
trdd-id: VALGQRE0
title: Validate exam ids before they become file paths
column: complete
status: archived
created: 2026-12-23T12:34:46+0100
updated: 2026-12-23T14:47:39+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:34:46+0100
priority: 2
implementation-commits: [7438092, 2376804, e0414da]
---

# Validate exam ids before they become file paths

## Problem
Severity medium. Finding F30 of the second audit (digest-output.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

medium. exam-export writes outside the plugin via question id. exam.py:75
id `x/../../../../../esc`, topic vacuum, no exam-check: `exam-export` exit 0, file created at <ws>/../esc/prompt.md. export also rmtree-s only `exam-*` (not the escaped dir).
Consequence: examiner (reads untrusted atoms) can steer a write outside the workspace.

## Design
validate id with NAME in load().

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:34:46+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-23T14:29:20+0100 — column → dev by main-agent@expert-forger.
- 2026-12-23T14:47:39+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column dev).

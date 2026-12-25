---
trdd-id: 4ROCVGAY
title: Count a check only for the plugin it was run on
column: complete
status: archived
created: 2026-12-23T12:32:27+0100
updated: 2026-12-25T01:07:32+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:32:27+0100
priority: 1
implementation-commits: [ad8ad43]
---

# Count a check only for the plugin it was run on

## Problem
Severity high. Finding F17 of the second audit (digest-output.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

high. check-plugin on another folder counts for this workspace. audit.py:49-55, 58-68
Break out/pg-expert/agents/pg-expert.md (content `broken`), delete checks.jsonl; `check-plugin /tmp/.../other` (a good copy) then `audit` -> `# Audit: pg-expert` with `validate --strict | 0 | PASS other`.
Consequence: AUDIT of a broken plugin shows PASS; status CHECK `[x]`.

## Design
record plugin path + hash in the log; audit/status use only entries for this plugin.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:32:27+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-25T00:03:38+0100 — column → dev by main-agent@expert-forger.
- 2026-12-25T00:03:53+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-25T01:07:32+0100 — COMPLETE by main-agent@expert-forger. No open finding on its code after the reviews of 2026-12-25.

## Result

ad8ad43, by TRDD-H3DMLHDZ: each result holds a hash of the plugin it was run on. A check of another folder counts only if that holds the same files.

---
trdd-id: 9X4PX3DU
title: Redact overlapping secrets without eating the text after them
column: complete
status: archived
created: 2026-12-23T12:27:39+0100
updated: 2026-12-23T13:52:57+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:27:39+0100
priority: 1
implementation-commits: [ae00588]
---

# Redact overlapping secrets without eating the text after them

## Problem
Severity high. Finding H1 of the second audit (ingest.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED gate.py:52-56 - overlapping secret hits eat following text
Repro: F gate.clean("key sk-ant-"+"A1b2"*10+" AFTER-TEXT-MUST-SURVIVE: keep this whole sentence please.") -> `'key [REDACTED:openai-key]E: keep this whole sentence please.'`. gate.clean('api_key = "sk-ant-..."\nNEXT LINE ONE is important.\nNEXT LINE TWO.') -> `'[REDACTED:assigned]'` (both lines gone).
Why: anthropic/openai/assigned spans overlap; later replacements use stale offsets.
The main agent repeated the reproduction on 2026-12-23 with the same result.

## Design
merge overlapping spans before replacing.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:27:39+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-23T13:52:55+0100 — column → dev by main-agent@expert-forger.
- 2026-12-23T13:52:57+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column dev).

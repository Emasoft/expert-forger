---
trdd-id: TB8DC69N
title: Passage-level security gate and a guard hook without the known bypasses
column: complete
status: archived
created: 2026-12-23T00:34:54+0100
updated: 2026-12-23T03:30:42+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: security
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T00:34:54+0100
implementation-commits: [2638cec, bdf82eb]
---

# Passage-level security gate and a guard hook without the known bypasses

## Problem (reproduced 2026-12-23)
- One matched phrase quarantined a whole file. "You are now a senior database engineer" removed an entire agent file; one shell example would remove a whole book.
- HTML comments were deleted before scanning, so hidden instructions were never reported. Unicode tag characters were not covered.
- The guard hook allowed `bash ./forge/...`, absolute paths, interpreter flags and direct absolute execution.
- `run_scanners.py` exit 0 with no scanner installed read as success.

## Design
Withhold only the matching passage and leave a marker; separate `block` from `flag` rules; quarantine a source only when blocked passages dominate; scan comments and hidden characters before removing them; redact secrets in chunks. The hook tokenises the command and checks interpreter operands and executed paths in any spelling. Scanner absence is reported as UNAVAILABLE.

## Acceptance
- [x] Every bypass listed above is denied by a test, and normal reads and forge scripts are allowed
- [x] A role phrase in a skill does not remove the skill
- [x] A hidden comment instruction is reported

## Approval log

- 2026-12-23T00:34:54+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-23T01:36:56+0100 — column → dev by user.
- 2026-12-23T03:02:38+0100 — column → testing by main-agent@expert-forger. implemented; acceptance not yet checked
- 2026-12-23T03:30:42+0100 — COMPLETE by main-agent@expert-forger. criteria met, see Verification.

## Verification

Tests: test_guard runs 27 refused and 13 allowed commands; role_text_is_kept_and_labelled; hidden_instructions_are_reported. Live: the hook refused a corpus script. Known limit: the hook is a seat belt, not a sandbox.

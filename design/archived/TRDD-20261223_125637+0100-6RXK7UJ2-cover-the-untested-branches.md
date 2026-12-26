---
trdd-id: 6RXK7UJ2
title: Cover the untested branches
column: complete
status: archived
created: 2026-12-23T12:56:37+0100
updated: 2026-12-26T07:44:53+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: feature
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:56:37+0100
priority: 2
implementation-commits: [8724bf5, b2921c4, c1d51b9]
---

# Cover the untested branches

## Problem
No test exists for: skipped paid graders, the skill scanner, hook checks, topic packets in several parts, tilde fences, the fetch path of `add <url>`, OCR failure, and all scenarios of the critical findings.

## Design
Add tests with small fixtures and fake executables for the external tools.

## Acceptance
- [x] Each named branch has a test that fails when the branch is broken

## Approval log

- 2026-12-23T12:56:37+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-26T04:54:52+0100 — column → dev by main-agent@expert-forger.
- 2026-12-26T04:54:56+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-26T07:44:53+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

The reach of the tests was measured: 94 percent of the lines and branches of forgekit; uce_worker.py, which needs the model, is not reached at all. New file tests/test_edges.py with 28 tests for refusals and failing tools. Most branches named above had tests by then; topic packets in parts and skipped paid graders had none.
Then 32 behaviours were broken one at a time in a copy: the named branches, some others, and four behaviours of the critical cards. Four went unnoticed at first (tilde block in the chunker, a tesseract that fails, a redirect to ftp, a packet that nobody read) and are noticed now. Of the critical cards K7LJTZ2Z and 0BLCWCGX only their commits were checked: both brought tests.
Found on the way: the validator knew a plugin by its folder, and an installed one lies in a folder named after its version, so its own names with a prefix gave a warning.
Corrected and completed on 2026-12-26, before closing. (1) The statement that uce_worker.py is not reached at all is wrong: coverage shows 0 percent because the worker runs in an environment of its own, but test_concepts.Model runs it with the real model where that is installed, as on this Mac; elsewhere, also on GitHub, those tests are skipped. (2) Measured again with the processes that the tests start: 96 percent in all, the guard 95 percent. (3) K7LJTZ2Z (a paragraph without a mark) and 0BLCWCGX (a section "not covered") were broken in a copy too: the tests notice both. (4) The test that a list is no statement passed for any refusal; it now asks for the reason (c1d51b9).

---
trdd-id: HUI5QM7X
title: Redact personal data in private notes or say that it is kept
column: complete
status: archived
created: 2026-12-23T12:55:36+0100
updated: 2026-12-26T04:03:28+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:55:36+0100
priority: 3
implementation-commits: [e461b24]
---

# Redact personal data in private notes or say that it is kept

## Problem
Severity low. Finding S-02 of the second audit (security.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED. Emails and phones are never redacted
gate.py:34, :43-56. `find_secrets(personal=True)` has no caller (`redact` :53 and validate.py:211 use the default). `mario.rossi@gmail.com` and `+39 333 123 4567` kept.

## Design
redact PII in `clean()` for local/notes sources, or delete the dead patterns and say so in README.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:55:36+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-26T02:40:29+0100 — column → dev by main-agent@expert-forger.
- 2026-12-26T02:40:36+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-26T04:03:28+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

By the report of the worker (2026-12-25): The uncalled e-mail and phone patterns and the 'personal' parameter are deleted; a comment in gate.py says personal data is kept. test_read.PersonalData failed before (patterns present) and passes.
It left open: README must say that personal data is kept (sentence in docs).
The README says that personal data is kept.
The sentence stands in the README under Limits.

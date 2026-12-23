---
trdd-id: HUI5QM7X
title: Redact personal data in private notes or say that it is kept
column: todo
status: tasked
created: 2026-12-23T12:55:36+0100
updated: 2026-12-23T12:55:36+0100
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
---

# Redact personal data in private notes or say that it is kept

## Problem
Severity low. Finding S-02 of the second audit (security.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED. Emails and phones are never redacted
gate.py:34, :43-56. `find_secrets(personal=True)` has no caller (`redact` :53 and validate.py:211 use the default). `mario.rossi@gmail.com` and `+39 333 123 4567` kept.

## Design
redact PII in `clean()` for local/notes sources, or delete the dead patterns and say so in README.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:55:36+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.

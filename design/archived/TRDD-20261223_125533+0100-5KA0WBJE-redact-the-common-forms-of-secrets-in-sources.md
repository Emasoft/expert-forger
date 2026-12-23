---
trdd-id: 5KA0WBJE
title: Redact the common forms of secrets in sources
column: complete
status: archived
created: 2026-12-23T12:55:33+0100
updated: 2026-12-23T13:54:39+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:55:33+0100
priority: 2
implementation-commits: [ae00588]
---

# Redact the common forms of secrets in sources

## Problem
Severity medium. Finding S-01 of the second audit (security.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED. Common secret forms reach chunks unredacted
scripts/forgekit/gate.py:22-33 (assigned: :32).
Kept by `clean()` (fake values): `API_KEY=...` and `password: ...` unquoted; `aws_secret_access_key = ...`; `SECRET_KEY = "..."`, `DB_PASSWORD="..."` (`\b` does not match after `_`); JSON `{"api_key": "..."}` (quote before colon); `Authorization: Bearer ...`; database addresses that hold a user name and a password; `sk_live_`, `npm_`, `hf_`, `glpat-`; a quoted password without a digit; a value containing "Sample" (PLACEHOLDER matches inside the secret). Controls redacted: `api_key = "..."`, `password: "..."` quoted, AKIA, ghp_, JWT.
Consequence: secrets in user-supplied files go to model packets and can end up in the forged plugin; `validate` uses the same rules, so it does not catch them either.
The main agent repeated the reproduction on 2026-12-23 with the same result.

## Design
allow prefixes/suffixes around the key name, optional quotes, add URL-credential, Bearer and the missing vendor prefixes; apply PLACEHOLDER to whole values only.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:55:33+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-23T13:54:37+0100 — column → dev by main-agent@expert-forger.
- 2026-12-23T13:54:39+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column dev).

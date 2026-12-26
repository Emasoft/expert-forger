---
trdd-id: 0TGX6T2A
title: Refuse a secret file that is added directly
column: complete
status: archived
created: 2026-12-23T12:31:02+0100
updated: 2026-12-26T04:01:10+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:31:02+0100
priority: 3
implementation-commits: [2e7fce2]
---

# Refuse a secret file that is added directly

## Problem
Severity low. Finding L6 of the second audit (ingest.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED sources.py:99-105: `add <file>` of `.env` copies it into the corpus (SECRET_FILES not applied to single files). For security auditor.
Finding S-03 of the security audit adds: a folder copy also takes .ENV, .envrc, prod.env, secrets.yaml, credentials, .git-credentials, .aws/credentials, .ssh/config, ID_RSA, server.PEM, service-account.json, vault.kdbx and .zsh_history. Wanted: compare without case, extend the list, skip .aws and .ssh.

## Design
See the problem.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:31:02+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-26T02:13:01+0100 — column → dev by main-agent@expert-forger.
- 2026-12-26T02:13:08+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-26T04:01:10+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

By the report of the worker (2026-12-25): Reproduced on the base code (af6adda): add .env did not refuse, and a folder copy took .ENV, .envrc, prod.env, secrets.yaml, credentials, .ssh/config, server.PEM, vault.kdbx and the other S-03 names. Now names are compared without case, the list is longer, .aws and .ssh are skipped, and add and add-github refuse such a file or folder. test_fetch.Secrets: both tests fail on the base code and pass now. forge-source SKILL.md says it.

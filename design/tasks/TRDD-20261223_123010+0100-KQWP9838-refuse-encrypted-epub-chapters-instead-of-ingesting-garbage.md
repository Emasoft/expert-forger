---
trdd-id: KQWP9838
title: Refuse encrypted epub chapters instead of ingesting garbage
column: todo
status: tasked
created: 2026-12-23T12:30:10+0100
updated: 2026-12-23T12:30:10+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:30:10+0100
priority: 2
---

# Refuse encrypted epub chapters instead of ingesting garbage

## Problem
Severity medium. Finding M6 of the second audit (ingest.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED convert.py:130 - DRM/encrypted epub ingested as garbage
encryption.xml + license.lcpl (no rights.xml), random chapter bytes -> binary junk returned as text. UTF-16 chapter also -> junk with raw tags.

## Design
refuse when a spine item is listed in encryption.xml (font obfuscation excepted); detect BOM.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:30:10+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.

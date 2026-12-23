---
trdd-id: R3O3QTOX
title: Close the smaller gaps of the plugin scan
column: todo
status: tasked
created: 2026-12-23T12:55:58+0100
updated: 2026-12-23T12:55:58+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:55:58+0100
priority: 3
---

# Close the smaller gaps of the plugin scan

## Problem
Severity low. Finding V-03 of the second audit (security.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED. Smaller validator gaps
- validate.py:26-33: a scanned plugin with `third_party/x/NOTICE` naming `skills/k` turns its warnings into notes (`ok=True`; control `ok=False`).
- validate.py:205-209: the secret scan skips folders named `forge` or `*_dev` or `.claude` (an AKIA key in `skills/forge/SKILL.md` gave `ok=True`; control flagged) and skips `.txt`/`.env`/extensionless files.
- validate.py:165: `{"hooks": []}` crashes with AttributeError.

## Design
honour NOTICE only for the forger own tree; skip only workspace folders; scan all text files; catch AttributeError.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:55:58+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.

---
trdd-id: 8WI5SLH1
title: Remove false errors of the validator on normal text
column: todo
status: tasked
created: 2026-12-23T12:36:47+0100
updated: 2026-12-23T12:36:47+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:36:47+0100
priority: 3
---

# Remove false errors of the validator on normal text

## Problem
Severity low. Finding F44 of the second audit (digest-output.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

low. validate.py:214, 154. `CLI validate <plug> --strict` -> exit 1 each: skill text a path below the home folder of a service account -> `warn ... holds a home-folder path of a real machine`; command text `ps aux | awk "{print $1}"` -> `ERROR commands/c.md: arguments are 0-based: ...`; skill text ``The `walwriter` agent`` -> `warn ... names agent `walwriter`, which is not in this plugin`.

## Design
allow system home paths; ignore `$n` in code spans; narrow the name match.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:36:47+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.

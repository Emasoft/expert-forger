---
trdd-id: DO3GN2EU
title: Remove the invented IF syntax from the command guide
column: todo
status: tasked
created: 2026-12-23T13:07:20+0100
updated: 2026-12-23T13:07:20+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T13:07:20+0100
priority: 2
---

# Remove the invented IF syntax from the command guide

## Problem
Severity medium. Finding M1 of the second audit (bundled-skills.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

`$IF(...)` does not exist
- Where: command-development/SKILL.md:438; plugin-features-reference.md:454,497.
- Doc: no hit for `$IF` in any mods-doc skill (regex search). The text reaches the model literally.
-
The main agent repeated the reproduction on 2026-12-23 with the same result.

## Design
write the condition in prose.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T13:07:20+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.

---
trdd-id: X19M9543
title: Make the tmux examples safe against values from a file
column: todo
status: tasked
created: 2026-12-23T13:08:47+0100
updated: 2026-12-23T13:08:47+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T13:08:47+0100
priority: 3
---

# Make the tmux examples safe against values from a file

## Problem
Severity low. Finding L5 of the second audit (bundled-skills.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

tmux send-keys with file-controlled values
- plugin-settings/SKILL.md:256, real-world-examples.md:80-82: values from a project file are typed plus Enter into another session.

## Design
validate the session name, pass text with `-l`.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T13:08:47+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.

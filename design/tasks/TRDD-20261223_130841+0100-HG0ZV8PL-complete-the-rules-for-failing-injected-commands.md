---
trdd-id: HG0ZV8PL
title: Complete the rules for failing injected commands
column: todo
status: tasked
created: 2026-12-23T13:08:41+0100
updated: 2026-12-23T13:08:41+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T13:08:41+0100
priority: 3
---

# Complete the rules for failing injected commands

## Problem
Severity low. Finding L4 of the second audit (bundled-skills.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

injected-command failure rules incomplete
- command-development/SKILL.md:368 section. Omitted: an unapproved command aborts the invocation (skills:774-776); exit 1 from search/compare commands is normal (skills:763).

## Design
add both.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T13:08:41+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.

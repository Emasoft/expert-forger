---
trdd-id: T0GBLB1S
title: Correct hook patterns that do not do what they say
column: todo
status: tasked
created: 2026-12-23T13:07:44+0100
updated: 2026-12-23T13:07:44+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T13:07:44+0100
priority: 2
---

# Correct hook patterns that do not do what they say

## Problem
Severity medium. Finding M7 of the second audit (bundled-skills.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

hook patterns that do not do what they say
- advanced.md:50 "command hook quickly approves safe commands, while the prompt hook analyzes everything else": hooks:430 all matching hooks run in parallel; both branches of the script exit 0.
- patterns.md:215 eslint output with exit 0 in PostToolUse: hooks:828 goes to the debug log, Claude never sees it.
- advanced.md:268 and plugin-structure/examples/standard-plugin.md:455-493 block Stop without reading `stop_hook_active`: hooks:2700-2702 (loops until the 8-block cap).
- standard-plugin.md:428 prompt hook told to use the code-standards skill and "suggest improvements": it is a single model call, and `ok:false` on PreToolUse ends the turn (hooks:3934).
- patterns.md and migration.md PreToolUse prompt hooks never set `continueOnBlock`, so each denial ends the turn (hooks:3934).
-

## Design
correct these five.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T13:07:44+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.

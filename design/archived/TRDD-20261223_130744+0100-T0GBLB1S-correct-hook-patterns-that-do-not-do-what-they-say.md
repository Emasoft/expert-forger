---
trdd-id: T0GBLB1S
title: Correct hook patterns that do not do what they say
column: complete
status: archived
created: 2026-12-23T13:07:44+0100
updated: 2026-12-26T04:06:13+0100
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
implementation-commits: [8317630]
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
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T13:07:44+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-26T02:56:15+0100 — column → dev by main-agent@expert-forger.
- 2026-12-26T02:56:19+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-26T04:06:13+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

By the report of the worker (2026-12-25): In hook-development: every PreToolUse prompt hook now sets continueOnBlock, advanced.md no longer says the command hook spares the prompt hook, its Stop script reads stop_hook_active, and the eslint example reaches Claude with exit 2. test_guides_a.HookPatterns (4 tests) failed before and passes now.
It left open: plugin-structure/examples/standard-plugin.md is not my file and still has the prompt hook that names a skill, without continueOnBlock, and a Stop script without stop_hook_active. See docs.
Correction: the example standard-plugin.md was corrected in 8317630: its prompt hook sets continueOnBlock, and its Stop script reads stop_hook_active.

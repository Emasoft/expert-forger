---
trdd-id: DO3GN2EU
title: Remove the invented IF syntax from the command guide
column: complete
status: archived
created: 2026-12-23T13:07:20+0100
updated: 2026-12-26T04:05:25+0100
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
implementation-commits: [8317630]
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
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T13:07:20+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-26T02:31:33+0100 — column → dev by main-agent@expert-forger.
- 2026-12-26T02:31:36+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-26T04:05:25+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

By the report of the worker (2026-12-25): $IF( stood in command-development/SKILL.md and twice in plugin-features-reference.md. All three are prose now. test_guides_a.Commands.test_no_guide_uses_a_condition_syntax_that_does_not_exist failed before and passes now.

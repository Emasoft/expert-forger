---
trdd-id: 2EQBB34Q
title: Shorten the four long skills and name every file they keep
column: todo
status: tasked
created: 2026-12-23T13:07:54+0100
updated: 2026-12-23T13:07:54+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T13:07:54+0100
priority: 2
---

# Shorten the four long skills and name every file they keep

## Problem
Severity medium. Finding M9 of the second audit (bundled-skills.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

the skills break their own size rule; files unreachable
- Lines: command-development/SKILL.md 905, hook-development 724, mcp-integration 560, plugin-settings 559; skill-development/SKILL.md:196,314 says under 500.
- Validator notes (38 in all, hidden by `validate`): never named: command-development advanced-workflows, documentation-patterns, interactive-commands, marketplace-considerations, testing-strategies, both examples; plugin-structure component-patterns, manifest-reference, all 3 examples (only "see references/ and examples/", SKILL.md:493); hook scripts/README.md.
- Consequence: forger pays up to 900 lines per load; unnamed files are unlikely to be read.
-

## Design
move detail to references; name each kept file.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T13:07:54+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.

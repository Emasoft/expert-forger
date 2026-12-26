---
trdd-id: 2EQBB34Q
title: Shorten the four long skills and name every file they keep
column: complete
status: archived
created: 2026-12-23T13:07:54+0100
updated: 2026-12-26T04:06:37+0100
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
implementation-commits: [8317630, eeedf4a]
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
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T13:07:54+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-26T02:15:49+0100 — column → dev by main-agent@expert-forger.
- 2026-12-26T02:15:54+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-26T04:06:37+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

By the report of the worker (2026-12-25): plugin-structure/SKILL.md now names its two references and three examples instead of only the two folders. It is 498 lines. test_guides_b.EveryFileIsNamed failed before and passes now; agent-development and skill-development already named their files.
It left open: The four long skills (command-development, hook-development, mcp-integration, plugin-settings) and their unnamed files were not touched.
The four guides have 130 to 250 lines now. A second reader compared them with the old text.
Correction: the four long skills were shortened in eeedf4a, and each names its files.

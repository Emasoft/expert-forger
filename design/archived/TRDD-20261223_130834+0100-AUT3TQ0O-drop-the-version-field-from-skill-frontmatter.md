---
trdd-id: AUT3TQ0O
title: Drop the version field from skill frontmatter
column: complete
status: archived
created: 2026-12-23T13:08:34+0100
updated: 2026-12-26T04:08:14+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T13:08:34+0100
priority: 3
implementation-commits: [8317630]
---

# Drop the version field from skill frontmatter

## Problem
Severity low. Finding L3 of the second audit (bundled-skills.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

`version:` in skill frontmatter
- All 7 bundled SKILL.md and the template at skill-development/SKILL.md:168. skills:449 packaging/upload fails on unknown keys; skill-reviewer.md calls it unrecognized.

## Design
drop.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T13:08:34+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-26T02:26:20+0100 — column → dev by main-agent@expert-forger.
- 2026-12-26T02:26:26+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-26T04:08:14+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

By the report of the worker (2026-12-25): `version:` is removed from the frontmatter of agent-development, skill-development and plugin-structure, from the skill-development template, and the plugin-structure README line that asked to update it. The skills documentation lists no such field and says an upload refuses unknown keys. test_guides_b.NoVersionInSkills failed before and passes now.
It left open: command-development, hook-development, mcp-integration and plugin-settings SKILL.md still have `version:`; see docs.
Correction: no SKILL.md of the plugin has a version field since 8317630.

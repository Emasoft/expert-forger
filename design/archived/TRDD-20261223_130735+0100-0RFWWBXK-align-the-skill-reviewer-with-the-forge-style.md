---
trdd-id: 0RFWWBXK
title: Align the skill reviewer with the forge style
column: complete
status: archived
created: 2026-12-23T13:07:35+0100
updated: 2026-12-26T04:05:55+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T13:07:35+0100
priority: 2
implementation-commits: [8317630]
---

# Align the skill reviewer with the forge style

## Problem
Severity medium. Finding M5 of the second audit (bundled-skills.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

skill-reviewer fights forge-draft
- agents/skill-reviewer.md:64,104 demand "This skill should be used when..." and imperative form.
- skills/forge-draft/SKILL.md:33 demands what it does, then `Use for`, under 400 characters.
- skills/forge-verify/SKILL.md:19 runs skill-reviewer on forged skills.
- Consequence: review pushes forged descriptions away from the forge design.
-

## Design
make the reviewer accept the forge-draft style.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T13:07:35+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-26T02:12:11+0100 — column → dev by main-agent@expert-forger.
- 2026-12-26T02:12:22+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-26T04:05:55+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

By the report of the worker (2026-12-25): skill-reviewer demanded 'This skill should be used when...' and imperative form everywhere. It now accepts that form and the forge-draft form (what it does, then `Use for`, under 400 characters), and leaves statements of fact as they are. test_guides_b.SkillReviewer failed before and passes now.
It left open: skill-development still teaches only the third-person 'This skill should be used when' form; the card names the reviewer only.

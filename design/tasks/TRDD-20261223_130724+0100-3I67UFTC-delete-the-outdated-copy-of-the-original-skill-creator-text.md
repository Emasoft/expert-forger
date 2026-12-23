---
trdd-id: 3I67UFTC
title: Delete the outdated copy of the original skill creator text
column: todo
status: tasked
created: 2026-12-23T13:07:24+0100
updated: 2026-12-23T13:07:24+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T13:07:24+0100
priority: 2
---

# Delete the outdated copy of the original skill creator text

## Problem
Severity medium. Finding M2 of the second audit (bundled-skills.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

skill-creator-original.md is stale
- Where: skills/skill-development/references/skill-creator-original.md:32-34,81-85.
- Text: name and description "(required)", body "<5k words", "Unlimited*".
- Doc: skills:409 "All fields are optional". 71% of its lines repeat SKILL.md; upstream file unchanged.
-

## Design
cut the file and its pointer.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T13:07:24+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.

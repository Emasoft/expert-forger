---
trdd-id: SBF85U0K
title: Complete the change notices for the bundled files
column: todo
status: tasked
created: 2026-12-23T13:08:53+0100
updated: 2026-12-23T13:08:53+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T13:08:53+0100
priority: 3
---

# Complete the change notices for the bundled files

## Problem
Severity low. Finding L6 of the second audit (bundled-skills.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

NOTICE gaps (third_party/plugin-dev/NOTICE)
- LICENSE:98-99 (Apache 4(b)) asks modified files to carry notices; the files carry none, only NOTICE does.
- First bullet "System prompt text is otherwise unchanged" is contradicted by the later bullet and the diff: agent prompts changed (colors, tools/Skill note, validator steps).
- Word-limit removal is listed for skill-development only; skill-reviewer.md had it too.
- Upstream checked against marketplaces/claude-plugins-official (commit c9308d8, matches).
- Limit: only 7 of the 46 differing files were content-diffed; the other 39 were not compared against NOTICE.
-

## Design
add one notice line per modified file or an explicit file list; correct the two sentences.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T13:08:53+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.

---
trdd-id: X19M9543
title: Make the tmux examples safe against values from a file
column: complete
status: archived
created: 2026-12-23T13:08:47+0100
updated: 2026-12-26T04:08:33+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T13:08:47+0100
priority: 3
implementation-commits: [8317630]
---

# Make the tmux examples safe against values from a file

## Problem
Severity low. Finding L5 of the second audit (bundled-skills.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

tmux send-keys with file-controlled values
- plugin-settings/SKILL.md:256, real-world-examples.md:80-82: values from a project file are typed plus Enter into another session.

## Design
validate the session name, pass text with `-l`.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T13:08:47+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-26T02:59:40+0100 — column → dev by main-agent@expert-forger.
- 2026-12-26T02:59:43+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-26T04:08:33+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

By the report of the worker (2026-12-25): Both tmux examples typed values from the settings file unchecked, followed by Enter. They now accept only plain names and numbers and send the text with -l, with Enter in a separate call. test_guides_a.Tmux failed before (8 cases) and passes now.
It left open: Run against a fake tmux only, not a real session.
Repaired after an independent review: Reproduced in test_guides_a.Tmux: quoted, commented, slashed and accented values sent nothing (the long hook already handled plain double quotes), and refusals printed nothing on stdout. Both examples (SKILL.md and references/real-world-examples.md) now strip quotes and a trailing comment, allow / and UTF-8 letters and digits, and report a refusal with systemMessage. Injection values, including a duplicated agent_name key, are still refused. The test failed before and passes now. (shortened)

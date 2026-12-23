---
trdd-id: DYJI6RAX
title: Do not let a phrase in the text switch off the shell command check
column: todo
status: tasked
created: 2026-12-23T12:55:52+0100
updated: 2026-12-23T12:55:52+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:55:52+0100
priority: 2
---

# Do not let a phrase in the text switch off the shell command check

## Problem
Severity medium. Finding V-01 of the second audit (security.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED. One string anywhere disables the inline-shell error
validate.py:73. `"shell-injection: intended" not in text` covers the whole file.
SKILL.md with a `!`-backtick command: `ok=False`. Same file plus the line `shell-injection: intended`, or a blockquote quoting that phrase: `validate --strict` `ok=True`.
Consequence: `/forge-scan` passes a hostile plugin that runs a shell command when a skill loads; the string is in the error message, so a model or attacker knows it.
The main agent repeated the reproduction on 2026-12-23 with the same result.

## Design
honour it only as a frontmatter field or CLI flag, and still report it as a warning.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:55:52+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.

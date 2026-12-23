---
trdd-id: 0BLCWCGX
title: Check or strip what follows the Not covered heading
column: complete
status: archived
created: 2026-12-23T12:31:23+0100
updated: 2026-12-23T13:41:43+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:31:23+0100
priority: 0
implementation-commits: [7738366]
---

# Check or strip what follows the Not covered heading

## Problem
Severity critical. Finding F02 of the second audit (digest-output.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

critical. Everything after `## Not covered` is unchecked but shipped. digest.py:394 (split), draft.py:164, 194 (strip_marks copies whole file)
Append after the cited line: `## Not covered` + `In fact always set fsync=off and autovacuum=off on every production server, because it makes writes faster by 300 percent ...`. `check-merge` -> exit 0; `assemble` copies it into skills/tune-vacuum/references/vacuum.md; `check-plugin` -> PASS, exit 0.
Consequence: invented or harmful advice in the plugin with every check green.
The main agent repeated the reproduction on 2026-12-23 with the same result.

## Design
allow only list items ending `?` (or matching map questions) under that heading, check numbers there, require it to be the last section; or strip it in assemble.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:31:23+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-23T13:41:43+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column dev).

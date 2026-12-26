---
trdd-id: 8WI5SLH1
title: Remove false errors of the validator on normal text
column: complete
status: archived
created: 2026-12-23T12:36:47+0100
updated: 2026-12-26T04:02:02+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:36:47+0100
priority: 3
implementation-commits: [0b5532e]
---

# Remove false errors of the validator on normal text

## Problem
Severity low. Finding F44 of the second audit (digest-output.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

low. validate.py:214, 154. `CLI validate <plug> --strict` -> exit 1 each: skill text `/home/` + `postgres/data/` (joined, one path) -> `warn ... holds a home-folder path of a real machine`; command text `ps aux | awk "{print $1}"` -> `ERROR commands/c.md: arguments are 0-based: ...`; skill text ``The `walwriter` agent`` -> `warn ... names agent `walwriter`, which is not in this plugin`.

## Design
allow system home paths; ignore `$n` in code spans; narrow the name match.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:36:47+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-26T02:23:42+0100 — column → dev by main-agent@expert-forger.
- 2026-12-26T02:23:51+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-26T04:02:02+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

By the report of the worker (2026-12-25): Reproduced all three: a `/home/postgres/...` path warned, `$1` of awk in code was an error, and 'The `walwriter` agent' warned. Now the home folders of a fixed list of service accounts are allowed, `$1`-`$9` inside code spans or blocks do not count (a `$0` anywhere counts as read), and a single word in backticks before 'agent' or 'skill' is not reported as missing. tests/test_scan.py NormalText failed (10 failures) before and passes now.
It left open: A real 1-based mistake written only inside code (for example `gh pr view $1` in a code span) is no longer reported. A dangling single-word name in the order '`name` agent' is no longer reported; 'agent `name`' still is.

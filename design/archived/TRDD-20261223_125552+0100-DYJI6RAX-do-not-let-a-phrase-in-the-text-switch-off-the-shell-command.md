---
trdd-id: DYJI6RAX
title: Do not let a phrase in the text switch off the shell command check
column: complete
status: archived
created: 2026-12-23T12:55:52+0100
updated: 2026-12-26T04:03:57+0100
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
implementation-commits: [0b5532e]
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
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:55:52+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-26T02:32:03+0100 — column → dev by main-agent@expert-forger.
- 2026-12-26T02:32:08+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-26T04:03:57+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

By the report of the worker (2026-12-25): Reproduced: with the phrase 'shell-injection: intended' in the body or in a blockquote, a skill with an injected `git status` passed strict (errors 0, warnings 0). Now only the frontmatter field `shell-injection: intended` declares it, and it still gives a warning, so strict fails; without the field it is an error. Test tests/test_scan.py ShellMarker failed (3 failures) before and passes now.
It left open: One existing test now fails: tests/test_output.py Platform.test_an_injected_command_without_arguments_may_be_intended. It asserts the old body-phrase behaviour, and I may not edit that file. Apply the replacement in docs; I ran that new body and it passed. No CLI flag was added (cli.py is not mine).
Correction: the old test named above was corrected in 0b5532e; all tests pass.

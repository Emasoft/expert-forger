---
trdd-id: P2KODFZD
title: Fix the patterns of the example Bash guard
column: complete
status: archived
created: 2026-12-23T13:08:02+0100
updated: 2026-12-26T04:07:01+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T13:08:02+0100
priority: 2
implementation-commits: [8317630]
---

# Fix the patterns of the example Bash guard

## Problem
Severity medium. Finding M11 of the second audit (bundled-skills.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

validate-bash.sh regex and patterns
- examples/validate-bash.sh:20 `(\s|$)`: run on macOS, `\s` matches the letter s ("lss" matches, "echo x" does not). Inferred, not run: with GNU regex `\s` is whitespace, so `echo x; <destructive command>` exits 0 before every check.
- :37 `su*` matches `sum file` (run: asks for "elevated privileges").
-

## Design
remove the early exit; match `su` as a whole word.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T13:08:02+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-26T02:53:16+0100 — column → dev by main-agent@expert-forger.
- 2026-12-26T02:53:20+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-26T04:07:01+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

By the report of the worker (2026-12-25): Reproduced: 'sum file' asked for elevated privileges, 'echo x > /dev/null' was blocked, and 'lss; <rm with -rf>' passed. validate-bash.sh no longer approves a command by its first word, matches su as a whole word, and removes '> /dev/null|stdout|stderr|tty' before refusing writes under /dev. tests/test_guides_a.py BashGuard failed before (7 cases) and passes now.
It left open: Two snapshots (P2KODFZD appears twice in the log); the second tightens the /dev and su rules and also carries one reworded sentence of marketplace-considerations.md (KB4IDBSS). sudo is still matched by prefix at the start of a command only.
Repaired after an independent review: Reproduced: the new test cases for /dev/ttyUSB0, /dev/tty.usbserial-1, /dev/ttys003, /dev/null/../sda and /dev/stdout0 all exited 0 where 2 was expected. skills/hook-development/examples/validate-bash.sh now removes a harmless redirect with sed only when the name is followed by end of line, whitespace or one of ;&|()<>. Proof is test_guides_a.BashGuard, which failed before and passes now. It also checks that /dev/null followed by ), ;, &, | or a newline still passes.

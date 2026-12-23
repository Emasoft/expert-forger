---
trdd-id: P2KODFZD
title: Fix the patterns of the example Bash guard
column: todo
status: tasked
created: 2026-12-23T13:08:02+0100
updated: 2026-12-23T13:08:02+0100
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
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T13:08:02+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.

---
trdd-id: 1JJTFMNQ
title: Fix the wrong verdicts of the hook test script
column: todo
status: tasked
created: 2026-12-23T13:08:07+0100
updated: 2026-12-23T13:08:07+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T13:08:07+0100
priority: 2
---

# Fix the wrong verdicts of the hook test script

## Problem
Severity medium. Finding M12 of the second audit (bundled-skills.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

test-hook.sh wrong verdicts
- :209 `ok.sh in.json` (the usage example form): exit 127 "command not found", "Test failed"; a path with a space: exit 127.
- Missing second argument: prints usage, rc=0 (:22).
- Good executable hook by absolute path: passes.
-

## Design
run the script by quoted absolute path, no `bash -c` string; usage error exits 2.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T13:08:07+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.

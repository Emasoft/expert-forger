---
trdd-id: MXHQMACL
title: Remove the false warnings of the hook linter
column: todo
status: tasked
created: 2026-12-23T13:08:28+0100
updated: 2026-12-23T13:08:28+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T13:08:28+0100
priority: 3
---

# Remove the false warnings of the hook linter

## Problem
Severity low. Finding L2 of the second audit (bundled-skills.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

hook-linter.sh false verdicts
- :69 flags quoted variables as unquoted on all 3 shipped examples; :75 flags the `/usr/*` deny rule in validate-write.sh as a hardcoded path; on hooks/scripts/guard_exec.py it gives 4 shell-only warnings. A script with no shebang and unquoted `$input` is correctly rc=1.

## Design
skip non-shell files; drop checks 6 and 7.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T13:08:28+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.

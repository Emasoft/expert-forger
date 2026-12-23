---
trdd-id: 1CQMOJKZ
title: Remove the text of a removed source from the plugin and keep checking for it
column: todo
status: tasked
created: 2026-12-23T12:31:56+0100
updated: 2026-12-23T12:31:56+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:31:56+0100
priority: 1
---

# Remove the text of a removed source from the plugin and keep checking for it

## Problem
Severity high. Finding F11 of the second audit (digest-output.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

high. Removed source: its text stays in merged/plugin and the licence check no longer covers it. draft.py:214-234, 198
Restricted source; plugin file holds 60 copied words -> `copied passages: 1`. Add another source, `remove` the restricted one, `ingest`, `check-plugin` -> `copied passages: 0 (checked against 0 summarize-only chunks)`. SOURCES.md is built from current chunks, so it would drop the attribution too (READ-ONLY).
Consequence: copyrighted text ships, unlisted, check green.

## Design
fail assemble/check-plugin while atoms or merged ids point to removed chunks; keep removed restricted chunks in the overlap index.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:31:56+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.

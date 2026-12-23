---
trdd-id: RQ7D0KHD
title: Never publish a proprietary skill under the licence of its repository
column: todo
status: tasked
created: 2026-12-23T12:27:24+0100
updated: 2026-12-23T12:27:24+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:27:24+0100
priority: 0
---

# Never publish a proprietary skill under the licence of its repository

## Problem
Severity critical. Finding C1 of the second audit (ingest.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

critical CONFIRMED sources.py:74-85,355-359 - proprietary skill becomes MIT/verbatim
Repro: repo root LICENSE "MIT License"; skills/closed/SKILL.md `license: Proprietary. LICENSE.txt has complete terms`; skills/closed/LICENSE.txt "All rights reserved. Do not copy." `add_github(ws,"owner/multi","skills/closed",None,{})` -> `licence=MIT reuse=verbatim`. Whole repo add: same, one `licence=MIT` for every skill.
Why: LICENSE.txt yields "unknown", then line 358-359 retries on the clone root. Line 75 also discards any frontmatter value containing "license".
Consequence: copyrighted text copied verbatim into a published plugin.

## Design
a nearer LICENSE file or licence field that is not recognised must stop the search (result unknown); in a whole-repo add, detect licence per skill folder and store reuse per file.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:27:24+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.

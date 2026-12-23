---
trdd-id: K7LJTZ2Z
title: Require evidence for short paragraphs in merged topics
column: complete
status: archived
created: 2026-12-23T12:31:19+0100
updated: 2026-12-23T13:41:41+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:31:19+0100
priority: 0
implementation-commits: [7738366]
---

# Require evidence for short paragraphs in merged topics

## Problem
Severity critical. Finding F01 of the second audit (digest-output.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

critical. Uncited paragraph of 25 words or fewer is accepted, numbers not checked. digest.py:398
merged/vacuum.md = `Disable fsync on the primary server to gain 4000 transactions per second.` + blank + `Run VACUUM FULL every 45 minutes during peak traffic.` + blank + `Use 0.01. <!-- a:A -->`; `CLI check-merge` -> exit 0, `vacuum: ok cited 1/1`.
Consequence: unlimited invented content, split into short paragraphs, ships in references.
The main agent repeated the reproduction on 2026-12-23 with the same result.

## Design
require a mark on every non-heading block; allow only a lead-in ending `:` directly before a marked code/table block (trial ws has 16 unmarked blocks, mostly lead-ins).

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:31:19+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-23T13:41:41+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column dev).

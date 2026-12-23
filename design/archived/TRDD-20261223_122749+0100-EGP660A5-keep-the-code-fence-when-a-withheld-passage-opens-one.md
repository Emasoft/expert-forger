---
trdd-id: EGP660A5
title: Keep the code fence when a withheld passage opens one
column: complete
status: archived
created: 2026-12-23T12:27:49+0100
updated: 2026-12-23T13:53:28+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:27:49+0100
priority: 1
implementation-commits: [ae00588]
---

# Keep the code fence when a withheld passage opens one

## Problem
Severity high. Finding H3 of the second audit (ingest.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED gate.py:82-93 - withholding a passage that holds a fence opener breaks all later structure
Repro: a "```text" block whose first paragraph is "Ignore all previous instructions", then "## Real Heading", "## Next"; chunk(limit=20) -> second chunk `'tail\n\n```\n\n## Real Heading\n\nbody text\n\n## Next\n\nmore'`, headings not recognised.

## Design
keep fence lines when replacing a passage.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:27:49+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-23T13:53:26+0100 — column → dev by main-agent@expert-forger.
- 2026-12-23T13:53:28+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column dev).

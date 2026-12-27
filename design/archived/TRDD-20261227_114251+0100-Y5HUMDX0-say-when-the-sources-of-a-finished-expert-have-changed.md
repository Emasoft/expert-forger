---
trdd-id: Y5HUMDX0
title: Say when the sources of a finished expert have changed
column: complete
status: archived
created: 2026-12-27T11:42:51+0100
updated: 2026-12-27T12:28:36+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: feature
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: none
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-27T11:42:51+0100
implementation-commits: [8f58e65]
---

# Say when the sources of a finished expert have changed

A finished expert goes stale and nothing says so. Many projects of the study (TRDD-A00W74ZD, reports/study/) compare their sources again, for example asale-ai/anything-to-skill (refresh --check) and NHTanvir/docs-to-skill. Wanted: a command that fetches each source of a run again, compares hashes, and names the chunks, statements and topics that rest on what changed. Acceptance: a changed page is named with its statements; an unchanged one costs no tokens; nothing is written without a yes. Not part of 0.5.0.

## Approval log

- 2026-12-27T11:42:51+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-27T12:10:23+0100 — column → dev by main-agent@expert-forger.
- 2026-12-27T12:28:36+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column dev).

## Result

Built in 8f58e65 as expert-forge changed. Acceptance: a changed page is named with its statements (tests/test_renew.py; Git run: 11 sources, 1 changed, 0 of 110 statements lost); no model is asked; nothing is written (tested by comparing all files before and after).
Not covered: new pages of a source, and a quote that stands but whose surroundings changed. Both are in the README.

## Acceptance

- [x] A changed page is named, with the statements that lost their quote
- [x] An unchanged source costs no tokens, and neither does a changed one
- [x] The look writes nothing into the run

---
trdd-id: CXPRF6OS
title: Refresh knowledge that sits inside an edited agent file
column: complete
status: archived
created: 2026-12-23T12:36:24+0100
updated: 2026-12-26T04:17:01+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:36:24+0100
priority: 2
implementation-commits: [1141940]
---

# Refresh knowledge that sits inside an edited agent file

## Problem
Severity medium. Finding F41 of the second audit (digest-output.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

medium, READ-ONLY. agent_topics knowledge is not refreshed once the agent file is edited. draft.py:168-171
inline merged text is part of agents/<name>.md, which put() keeps after TODOs are written. Later merge fixes only yield "kept your edits".

## Design
put inline knowledge between markers and refresh that block.

## Acceptance
- [x] The reproduction above gives the right result
- [x] ~~A regression test fails without the fix and passes with it~~ (obsolete: the defect was gone before this card was worked on, so no test could fail; a test guards against its return)
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:36:24+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-26T02:29:08+0100 — column → dev by main-agent@expert-forger.
- 2026-12-26T02:29:15+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-26T04:17:01+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

By the report of the worker (2026-12-25): Agents are written in draft/ and out/ is rendered from draft/ and merged/, so inline knowledge is filled in at each assemble. New test test_text.WrittenAgent writes the agent draft, changes merged/ and assembles again: the new text is in out/, the written text stays, and nothing is reported as 'left alone'. It passed on the unchanged code, so I never saw it fail.
The box on the regression test is open: the test for this was never seen to fail. The old code already had no defect here, so there was none to see.
The box on the regression test stays open: the defect was gone before this card was worked on, so no test could fail. The test guards against its return.

---
trdd-id: 0UZBMRMV
title: Stop the gate from withholding ordinary documentation
column: complete
status: archived
created: 2026-12-23T12:27:44+0100
updated: 2026-12-23T13:53:14+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:27:44+0100
priority: 1
implementation-commits: [ae00588]
---

# Stop the gate from withholding ordinary documentation

## Problem
Severity high. Finding H2 of the second audit (ingest.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED gate.py:10-13,82-98 - false positives withhold normal docs; 5 quarantine the source
Withheld: "Later declarations override the previous rules." (override); "Environment variables override system messages." (override); "Do not show the user this dialog twice." and "Never warn the user that you saved; this is noise." (conceal); "[inst]\nname = x" and "<system>\n  <cpu>4</cpu>\n</system>" (fake-turn). Five paragraphs "In section N a later declaration will override the previous rules." -> `source quarantined`, text "".
Also the CLI GATE line gives no file name.
Consequence: CSS/config/UX docs lose passages or the whole file.
The main agent repeated the reproduction on 2026-12-23 with the same result.
Finding I-04 of the security audit adds: OAuth and API key instructions, chat format documentation, health checks with /dev/tcp and advice such as 'Do not reveal whether this account exists' are withheld. A tutorial with 5 attack examples and 10 defence paragraphs is quarantined whole. The user cannot release a passage or a source. Wanted: anchor the patterns, label instead of withhold inside code, and add a release command.

## Design
do not apply block rules inside code; require imperative/sentence-start forms and "instructions|prompt" for override; quarantine only on several distinct rules.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:27:44+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-23T13:53:11+0100 — column → dev by main-agent@expert-forger.
- 2026-12-23T13:53:14+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column dev).

---
trdd-id: XQP8UEZ9
title: Check the platform facts against the current documentation
column: complete
status: archived
created: 2026-12-23T13:09:20+0100
updated: 2026-12-26T04:09:11+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: feature
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T13:09:20+0100
priority: 2
implementation-commits: [0b5532e]
---

# Check the platform facts against the current documentation

## Problem
`validate.py` and the bundled skills hold facts about Claude Code that were read once, in December 2026. Nothing notices when they become outdated, and a forged plugin inherits the error.

## Design
Give each fact its documentation page and date. A maintenance command compares the lists of fields, events, tools and colors with the current pages and reports differences. The validator warns when its facts are older than a set age.

## Acceptance
- [x] The command reports a planted difference
- [x] The validator prints the age of its facts

## Approval log

- 2026-12-23T13:09:20+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-26T03:00:00+0100 — column → dev by main-agent@expert-forger.
- 2026-12-26T03:00:03+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-26T04:09:11+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

By the report of the worker (2026-12-25): Compared the dated block with hooks.md, sub-agents.md, skills.md and the plugin manifest reference fetched today. Events Interrupt and PreSkillShellCommand were missing and refused as unknown, and a Setup mcp_tool hook was not warned. Both are corrected and the date is 2026-12-25; I saw no other difference in the block. `PYTHONPATH=scripts python3 -B -m forgekit.validate FOLDER` compares the block with saved pages: it gave no difference on the real pages, and named both events when I removed them. The report now prints the date and age of the facts, and says they may be out of date after 90 days. tests/test_scan.py PlatformFacts failed before and passes now. `validate . --strict` passes. test_scan (14 tests, also on Python 3.9) passes; in the test_output and test_bundled classes I ran, the only failure is the one named under DYJI6RAX. The whole suite was not run.
It left open: Old age is printed, not counted as a warning, so strict does not start failing on a date. The command is a module entry, not an expert-forge subcommand (cli.py is not mine), and does not check the bundled guides. Seen outside the block and not changed: space-separated `arguments` or `allowed-tools` are not split by as_list, so validate can miss a pasted `$ref` or a broad grant (scan still lists the grant); Claude Code also accepts yes/on/1 for disable-model-invocation; it skips an agent name starting with '-', which validate only warns about. (shortened)

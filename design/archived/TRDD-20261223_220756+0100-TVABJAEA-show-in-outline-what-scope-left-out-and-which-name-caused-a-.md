---
trdd-id: TVABJAEA
title: Show in outline what scope left out and which name caused a warning
column: complete
status: archived
created: 2026-12-23T22:07:56+0100
updated: 2026-12-26T04:09:35+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T22:07:56+0100
priority: 2
implementation-commits: [1141940, 14671b3]
---

# Show in outline what scope left out and which name caused a warning

## Problem
Found in the trial forge of TRDD-YXVEHBNH on 2026-12-23 (SQLite performance, plugin's own agents).

After `scope`, `outline` lists excluded sections like all others and gives no total of what remains, so nobody can plan by tokens. The warning of `scope` names the topic that a pattern touches but not the excluded name that matched, so it cannot be acted on. It compares the first four letters of words, which also gives false warnings.

## Design
Mark excluded sections in `outline`, add the total in scope per source and for the corpus, and name the matching words in the warning.

## Acceptance
- [x] outline shows excluded sections as such and the total in scope
- [x] The warning names the excluded section and the word that matched
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T22:07:56+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-26T02:57:27+0100 — column → dev by main-agent@expert-forger.
- 2026-12-26T02:57:33+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-26T04:09:35+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

By the report of the worker (2026-12-25): Reproduced: outline showed excluded sections like the others, and the warning named only the topic. outline now marks lines '(out of scope)' or '(N out of scope)', in front of the line because an existing test reads the line ending, and gives the in-scope tokens per source and in total. The warning names the section and the word, ignores sections still partly in scope, and matches word forms instead of four first letters ('choir' no longer meets 'choice'). test_text.Excluded failed before and passes; test_digest.Leaving and Progress and test_ingest.Collecting pass. At the end, all 12 tests of test_text pass and validate --strict passes.
It left open: Words of the file path still count, so excluding one section of vacuum.md can warn about the topic vacuum.
Repaired after an independent review: The stemming lead was real: meets() was False for migrate/migration, create/creation and user/users. digest.stem now takes off the plural first and turns '-ation' into '-at'. test_text.Forms failed before (these pairs, and no WARNING for 'migration' against a topic with 'migrate') and passes now. The older pair test in test_text.Excluded still passes.

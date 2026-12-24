---
trdd-id: HENI5UCD
title: Do not let the audit copy text that its sources forbid to copy
column: complete
status: archived
created: 2026-12-24T00:57:02+0100
updated: 2026-12-24T01:12:00+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-24T00:57:02+0100
priority: 1
implementation-commits: [b8d84b5]
---

# Do not let the audit copy text that its sources forbid to copy

## Problem
Found in the trial forge of TRDD-YXVEHBNH on 2026-12-23 (SQLite performance, plugin's own agents).

`audit` lists unconfirmed and dropped statements word for word. A statement may hold a code line of a source that allows only a summary: such a line is accepted in the digest and put in new words by the merger. In the SQLite trial AUDIT.md repeated 22 words of a skill (a list of seven PRAGMA lines). `check-plugin`, which runs after `audit`, then failed on the generated file, and CHECK could not pass by any change of the drafts. The run went from COMPLETE back to CHECK.

## Design
A statement that shares a run of words with a source of that kind, long enough for the copy check to refuse, is named in the audit by its topic and its first words only. Use the same function as `check_overlap`, so that both agree.

## Acceptance
- [x] A run whose unconfirmed statement copies such a source reaches COMPLETE after audit and check-plugin
- [x] All other statements stand in the audit as before
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-24T00:57:02+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-24T01:12:00+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column todo).

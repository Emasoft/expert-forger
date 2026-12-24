---
trdd-id: TCXE41SY
title: Do not tell the expert to refuse what its references answer
column: complete
status: archived
created: 2026-12-24T00:51:12+0100
updated: 2026-12-24T01:49:12+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-24T00:51:12+0100
priority: 1
implementation-commits: [c786c16]
---

# Do not tell the expert to refuse what its references answer

## Problem
Found in the trial forge of TRDD-YXVEHBNH on 2026-12-23 (SQLite performance, plugin's own agents).

A merger marks a map question as open when a part of it is missing. `assemble` prints every open question under "The sources do not answer these questions. Say so instead of guessing" in the agent file. In the SQLite expert the list names questions whose main part the references answer, such as why SQLite returns SQLITE_BUSY in WAL mode. The expert is told to refuse them. The examinee noticed the contradiction and answered from the reference.

## Design
Tell apart what is not answered at all and what is answered in part. For a part, the agent file and the reference name only the missing piece, as the merger wrote it. The audit keeps both.

## Acceptance
- [x] A question that is open in part appears with its missing piece only
- [x] A question without any answer appears as before
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-24T00:51:12+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-24T01:40:48+0100 — column → dev by main-agent@expert-forger.
- 2026-12-24T01:49:12+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column dev).

## Notes

- Tried on a copy of the SQLite expert with its nine questions marked as answered in part: the agent file refuses none of them, and each reference names what is missing. No live merger has used the new verdict yet.

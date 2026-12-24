---
trdd-id: 4T3655A1
title: Do not delete statements when a map topic is renamed
column: complete
status: archived
created: 2026-12-23T12:31:49+0100
updated: 2026-12-24T22:25:28+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:31:49+0100
priority: 1
implementation-commits: [2d86519, e2fe060, 0e87b69, 7e04cac, 8ee1bbe]
---

# Do not delete statements when a map topic is renamed

## Problem
Severity high. Finding F10 of the second audit (digest-output.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

high. Topic renamed in map.tsv: check-atoms deletes the atoms from the worker file. digest.py:222-224, 234
Rename vacuum -> autovacuum; `check-atoms` -> `rejected 1 (unknown topic)`, worker file 2 -> 1 lines; `alias vacuum autovacuum`; `check-atoms` -> exit 0, `atoms 1` (was 2). The rejects file is removed; only a 600-char cut copy stays in rejected.jsonl.
Consequence: permanent silent knowledge loss after a map edit.

## Design
do not remove lines rejected only for unknown topic; report them as needing an alias.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:31:49+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-24T18:55:20+0100 — column → dev by main-agent@expert-forger.
- 2026-12-24T18:56:26+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-24T22:25:28+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

2d86519: a statement whose topic is not in the map stays in the worker's file, and the check waits for an alias. Aliases follow each other, also back. A topic that is no valid name is still refused.
e2fe060, after the review: when the map uses an old name for a new topic, the check names it and waits. Before, the statements went to the renamed topic in silence.
0e87b69: e2fe060 advised 'alias X X' for a reused name, which moved the finished statements to the new topic. That command is refused now, and the advice is another id for the new topic.
7e04cac, after the review: after renaming twice and back, a new topic with the name in between took over old statements in silence. It is named now, and an alias to an old name is refused.
8ee1bbe, after the review: rings of aliases that an earlier version wrote are read; the one name of a ring that is in the map is the present one.
Closed after the review, which asked for no change to 8ee1bbe.

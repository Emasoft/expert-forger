---
trdd-id: 2HD0XNQ5
title: Give the reader of a statement the whole section
column: complete
status: archived
created: 2026-12-23T23:50:40+0100
updated: 2026-12-24T01:39:26+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T23:50:40+0100
priority: 1
implementation-commits: [e8e75e5]
---

# Give the reader of a statement the whole section

## Problem
Found in the trial forge of TRDD-YXVEHBNH on 2026-12-23 (SQLite performance, plugin's own agents).

A sheet shows the paragraph of the quote and its neighbours. A statement that rests on a list needs the sentence before the list ("all of the following are true") and all its items. In the second session one sheet lacked the lead-in and the next the inner list, so the second reader called a correct statement wrong, and the forger withdrew it. The first reader had refused an incomplete version, and was right. An expert now lacks a condition that its source states.

## Design
Print the whole chunk, once for all statements of that chunk, and sort the statements by chunk. A chunk has at most about 800 tokens. Measure the size of the sheets before and after on the two trials.

## Acceptance
- [x] The lead-in and all items of a list stand on the sheet
- [x] The size of the sheets on both trials is in this card
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T23:50:40+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-24T01:39:26+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column todo).

## Notes

- Size of the sheets if every high-value or doubtful statement stood on them, in estimated tokens: PostgreSQL trial 54,015 with the paragraphs around the quote, 46,569 with whole chunks; SQLite trial 39,355 and 35,747. With only a few waiting statements a sheet can be longer than before, at most about 800 tokens for each chunk.
- The comparison above is a full load that normal use does not reach: sheets hold only what the packet reader left, 17 and then 1 statement in the first session of the SQLite trial. Small sheets get longer. To measure: the real sheets of the next run.
- 2026-12-24, live test: two readers (Haiku, first answer, no user rules) on two sheets with 52 statements of one PostgreSQL packet, 8 of them with planted errors. Both used the labelled files and the form on the sheet at once. 52 of 52 statements got a verdict that counts, 8 of 8 planted errors were called wrong, 4 of 44 real statements were refused as stronger than their source; on a later look one reader took one of those back. The sheets hold 50,644 bytes for these 52 statements, against 38,072 for 32 statements with the old paragraphs and 39,030 for the packet itself.

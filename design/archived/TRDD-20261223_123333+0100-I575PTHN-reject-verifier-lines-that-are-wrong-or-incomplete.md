---
trdd-id: I575PTHN
title: Reject verifier lines that are wrong or incomplete
column: complete
status: archived
created: 2026-12-23T12:33:33+0100
updated: 2026-12-25T01:07:02+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:33:33+0100
priority: 2
implementation-commits: [976f765, da61b75, 04432ab, d6c52b2, 49c60f9]
---

# Reject verifier lines that are wrong or incomplete

## Problem
Severity medium. Finding F25 of the second audit (digest-output.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

medium. Bad verdict lines are silently ignored or miscounted. digest.py:197-200
`{"atom":A,"verdict":"remove",...}`, `{"atom":A,"verdict":"drop"}` (no reason), `{"atom":"a00000000","verdict":"drop",...}` -> exit 0, A kept, output says `dropped by verifiers 1` (the nonexistent id).
Consequence: verifier rejections lost.

## Design
reject unknown verdict, missing reason, unknown atom id; count only real removals.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:33:33+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-24T21:19:18+0100 — column → dev by main-agent@expert-forger.
- 2026-12-24T21:19:36+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-25T01:07:02+0100 — COMPLETE by main-agent@expert-forger. No open finding on its code after the reviews of 2026-12-25.

## Result

976f765: a drop with another word, without a reason or with a wrong id is refused and stays open until written correctly. Only real removals are counted.
da61b75, after the review: any verdict had closed a refused statement that it named in 'fixes', a plain 'ok' too. A drop settles refused drops only, a statement refused statements only.
04432ab, after the review: a refused drop has an id of its own. Before, it took over the ids that it named, and could close a refused statement.
d6c52b2, after the review: the other direction. A refused statement that names a refused drop is no longer stored under the id of the drop.
49c60f9, after the review: a drop that broke off, that lacks its verdict, or that holds half a character stays open too. It was reported once and then forgotten.

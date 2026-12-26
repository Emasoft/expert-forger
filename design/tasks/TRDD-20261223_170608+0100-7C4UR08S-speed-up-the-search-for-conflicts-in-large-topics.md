---
trdd-id: 7C4UR08S
title: Speed up the search for conflicts in large topics
column: dev
status: tasked
created: 2026-12-23T17:06:08+0100
updated: 2026-12-26T17:44:49+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T17:06:08+0100
priority: 3
implementation-commits: [1141940]
---

# Speed up the search for conflicts in large topics

## Problem
On random texts and a loaded machine, `conflicts` took 10 to 13 s for 3,000 statements in one topic, `counterparts` about 9 s. `status` can run the second one twice.

## Design
Skip pairs without a shared setting or word by an index; keep the result of one run in the workspace, bound to the hash of the statements.

## Acceptance
- [ ] `status` on 3,000 statements in one topic takes under 5 s on an idle machine
- [ ] Same pairs as before on the trial

## Approval log

- 2026-12-23T17:06:08+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-26T17:44:49+0100 — column → dev by main-agent@expert-forger.

## Result

By the report of the worker (2026-12-25): conflicts and counterparts now compare only pairs that can pass, and one process computes each topic's counterparts once. Results were identical to the old code on 400 random topics (3658 conflict pairs, 5150 counterpart entries). On 3000 statements: conflicts 2.88 to 0.42 s and 4.31 to 1.25 s CPU; counterparts 2.39 to 1.21 s and 4.36 to 2.92 s. test_text.LargeTopic failed before (16.9 s CPU against a limit of 3) and passes; test_digest.Merge and Partly pass.
It left open: The 'status under 5 s' acceptance is not shown: on a 3000-statement workspace status went from 12.04 to 9.63 s CPU at a load above 80, and check_atoms alone took about 7 s (number checks against whole chunks, mostly core.py). No idle machine was available. That run stopped at DIGEST. Pairs were not compared on the real trial. No result is cached on disk.
Repaired after an independent review: On a copy of HEAD, test_text.LargeTopic takes 17.3 s of CPU against a limit of 3 s. It passes in the worktree. I changed nothing in it this round.
Not shown: status on 3,000 statements in under 5 s on an idle machine (9.6 s of processor time in one run on a busy one). The pairs are the same as before on 20 random topics of 200 statements and 3 of 3,000; the trial itself was not compared.

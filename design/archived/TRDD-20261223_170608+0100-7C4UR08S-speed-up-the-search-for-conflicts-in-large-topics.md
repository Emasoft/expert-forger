---
trdd-id: 7C4UR08S
title: Speed up the search for conflicts in large topics
column: complete
status: archived
created: 2026-12-23T17:06:08+0100
updated: 2026-12-26T18:13:27+0100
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
implementation-commits: [1141940, c7e50e5]
---

# Speed up the search for conflicts in large topics

## Problem
On random texts and a loaded machine, `conflicts` took 10 to 13 s for 3,000 statements in one topic, `counterparts` about 9 s. `status` can run the second one twice.

## Design
Skip pairs without a shared setting or word by an index; keep the result of one run in the workspace, bound to the hash of the statements.

## Acceptance
- [x] `status` on 3,000 statements in one topic takes under 5 s on an idle machine
- [x] Same pairs as before on the trial

## Approval log

- 2026-12-23T17:06:08+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-26T17:44:49+0100 — column → dev by main-agent@expert-forger.
- 2026-12-26T18:03:58+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-26T18:13:27+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

By the report of the worker (2026-12-25): conflicts and counterparts now compare only pairs that can pass, and one process computes each topic's counterparts once. Results were identical to the old code on 400 random topics (3658 conflict pairs, 5150 counterpart entries). On 3000 statements: conflicts 2.88 to 0.42 s and 4.31 to 1.25 s CPU; counterparts 2.39 to 1.21 s and 4.36 to 2.92 s. test_text.LargeTopic failed before (16.9 s CPU against a limit of 3) and passes; test_digest.Merge and Partly pass.
It left open: The 'status under 5 s' acceptance is not shown: on a 3000-statement workspace status went from 12.04 to 9.63 s CPU at a load above 80, and check_atoms alone took about 7 s (number checks against whole chunks, mostly core.py). No idle machine was available. That run stopped at DIGEST. Pairs were not compared on the real trial. No result is cached on disk.
Repaired after an independent review: On a copy of HEAD, test_text.LargeTopic takes 17.3 s of CPU against a limit of 3 s. It passes in the worktree. I changed nothing in it this round.
Not shown: status on 3,000 statements in under 5 s on an idle machine (9.6 s of processor time in one run on a busy one). The pairs are the same as before on 20 random topics of 200 statements and 3 of 3,000; the trial itself was not compared.
2026-12-26, main agent: status on 3,000 made-up statements in one topic (600 sections, 219,581 tokens; scripts_dev/tools/big_ws.py) took 5.3, 5.4 and 6.1 s of processor time before and 3.0, 2.9 and 2.9 s after, on a busy machine (load 70 to 90), so an idle one is not slower. The merge of that workspace was open; a run with a finished merge and a draft was not measured. The pairs of conflicts and counterparts are the same as with the code before 1141940 on the SQLite trial and on the PostgreSQL run.
Measured too with the merge finished and a draft of 80 blocks checked (scripts_dev/tools/big_finish.py): 3.4 to 3.6 s. 660 of 660 tests and the strict check pass on c7e50e5 with Python 3.15 and on ff0f37b with 3.9; no code lies between the two. No harness review saw c7e50e5; the main agent read the whole diff again: nothing changes the kept results, and each store has a limit.

---
trdd-id: T2WHA1LA
title: Check the agent and skill text against the digested statements
column: complete
status: archived
created: 2026-12-23T11:49:31+0100
updated: 2026-12-23T13:41:38+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T11:49:31+0100
priority: 0
implementation-commits: [d58128b, d18224d]
---

# Check the agent and skill text against the digested statements

## Problem
`check-merge` ties only `merged/<topic>.md` to the statements. The agent file and every `SKILL.md` body are written afterwards by the forging model, and nothing compares them with the evidence. They are the text the expert reads first.
Evidence (trial pg-tuning-expert, 2026-12-23): `skills/size-connections/SKILL.md` line 12 says "`work_mem` applies per connection". The three work_mem statements (a1ab70267, ac86b5732, a9bea4e36) do not say that. The sentence was added while drafting. The PostgreSQL 17 manual says it applies per query operation (sort or hash) and that the total can be many times the value. Validator, licence check, scanner and exam all passed.
Reader test, 2026-12-23: a haiku worker with the text of forge-verifier judged 8 blocks from another field. It found all 5 planted errors, passed 2 good blocks and called 1 borderline block wrong (an instruction where the source says 'a good start').

## Design
Drafted sentences carry the same `<!-- a:... -->` marks as merged text, or name the reference section they rest on. `assemble` or a new `check-draft` step verifies marks, numbers and identifiers, then strips the marks from the output. Unmarked factual sentences fail; pure routing and method steps are marked as such. A verifier worker compares each drafted rule with its cited statements for meaning.

## Acceptance
- [x] A drafted sentence with a number, a setting name or an absolute rule and no evidence fails the check
- [x] The work_mem sentence of the trial is reported by the check and corrected
- [x] Marks never reach the finished plugin
- [x] Tests cover pass, missing mark and wrong mark

## Approval log

- 2026-12-23T11:49:31+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-23T13:41:38+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column dev).

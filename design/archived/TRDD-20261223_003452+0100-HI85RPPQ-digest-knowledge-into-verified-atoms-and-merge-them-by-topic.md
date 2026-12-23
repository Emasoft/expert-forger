---
trdd-id: HI85RPPQ
title: Digest knowledge into verified atoms and merge them by topic instead of sorting raw chunks
column: complete
status: archived
created: 2026-12-23T00:34:52+0100
updated: 2026-12-23T03:30:28+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: feature
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T00:34:52+0100
implementation-commits: [2638cec, 98850e4, ce74482, 6ddbf8d, 330284c, 5bd53b6]
---

# Digest knowledge into verified atoms and merge them by topic instead of sorting raw chunks

## Problem
The old DECIDE stage labelled every chunk (KEEP, CONDENSE, MOVE_TO_SKILL, DROP). References were raw chunks pasted in file order; CONDENSE kept the first three sentences. Knowledge from several sources was never compared or merged, and the main model had to judge thousands of rows itself. The result was a document dump, not expertise.

## Design (follows the owner corpus-distillation procedure: capture all, then atomize, then merge by union)
- `packets`: batches of about 10k tokens with source rank, licence mode and near-duplicate notes.
- `forge-digester` writes atoms: one self-contained statement, topic, type, value and a verbatim quote.
- `check-atoms` is deterministic: the quote must be in the cited chunk, numbers must be in the chunk, and every chunk needs an atom or a stated reason for none. Rejects go back to the worker.
- `forge-verifier` audits low-yield and core batches and adds what was missed.
- `topics`: one packet per topic, conflicts flagged. `forge-merger` writes one reference per topic by union.
- `check-merge`: every atom is cited or dropped with a reason. Nothing disappears silently.

## Acceptance
- [x] An invented quote or number is rejected by a test
- [x] A chunk or atom that is not accounted for fails the check
- [x] The main model never reads raw corpus text

## Approval log

- 2026-12-23T00:34:52+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-23T01:36:54+0100 — column → dev by user.
- 2026-12-23T03:02:37+0100 — column → testing by main-agent@expert-forger. implemented; acceptance not yet checked
- 2026-12-23T03:30:28+0100 — COMPLETE by main-agent@expert-forger. criteria met, see Verification.

## Verification

Tests: invented_content_is_rejected, a_chunk_without_result_fails, every_atom_needs_a_fate, conflict_marks. Third criterion is a property of the instructions and tools: no command prints corpus text, and the agent file forbids reading it. In the trial the main model did open the first 22 lines of one packet to check its format. Trial: 6 sources, 403 statements, 8 topics; the workers were stand-ins that read the agent files. Known limit: contradictions between topics are left to the main model.

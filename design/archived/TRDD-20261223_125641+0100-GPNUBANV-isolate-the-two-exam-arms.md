---
trdd-id: GPNUBANV
title: Isolate the two exam arms
column: complete
status: archived
created: 2026-12-23T12:56:41+0100
updated: 2026-12-26T04:05:19+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: feature
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:56:41+0100
priority: 2
implementation-commits: [0ca4f4a]
---

# Isolate the two exam arms

## Problem
In way B nothing stops the expert from reading `exam/questions.jsonl`, which holds the answers, or the baseline from reading the plugin. Only the prompt forbids it.

## Design
Hand each arm a separate folder that holds only the sheet and, for the expert, a copy of the plugin. Keep the key outside. Search the transcripts for other paths where they are available.

## Acceptance
- [x] Neither arm gets a path to the key
- [x] forge-verify describes the new hand-out

## Approval log

- 2026-12-23T12:56:41+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-26T02:37:33+0100 — column → dev by main-agent@expert-forger.
- 2026-12-26T02:37:38+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-26T04:05:19+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

By the report of the worker (2026-12-25): Reproduced: `exam-sheet` wrote no line or folder per arm, so both examinees read the sheet inside the workspace; both new tests failed. Now it makes a random `forge/arm-<hex>/` folder per arm beside the workspace. Each holds the sheet, and the expert's also a plugin copy without `evals/`, `.git`, `node_modules` or links. It prints the start lines, `exam-grade` moves the answers into `exam/`, and the next hand-out removes the folders, which ignore themselves in git. forge-verify describes this. Tests in tests/test_arms.py (class Arms) pass; the `.gitignore` assertion was added with its fix. A second snapshot (a215cb1) holds that last change. A hook ("claude-autocommit", not me) committed part of this card's exam.py change as 757fb9f, with no card id; I left it.
It left open: Transcripts are not searched for other paths. The raw-sources arm (c) still gets workspace paths. This is no sandbox: the examinee has Read and could guess a path, and a hook refusing forge-examinee reads under forge/*/exam/ would help (hooks/ is not my file). The folders stay until the next hand-out. `exam-sheet` now refuses when there is no plugin to copy; that change sits in the LR1V05AQ snapshot.
Repaired after an independent review: Blocker, run inside the examined plugin. Reproduced with probe.py: `exam-sheet` exit 2, and `exam/field.jsonl` was in the expert's folder. `copy_plugin` in scripts/forgekit/exam.py now walks the tree itself. It skips top-level `evals/` and `forge/`, any folder holding brief.json, map.tsv and sources/, any `arm-<8 hex>` folder, `.git` and `node_modules`. `exam-sheet` now also refuses a run that is the plugin folder itself (my addition, not in the finding). Tests: test_arms.Copy.test_no_run_of_the_forger_is_copied_wherever_it_lies failed before with shutil.Error (copy into itself). (shortened)

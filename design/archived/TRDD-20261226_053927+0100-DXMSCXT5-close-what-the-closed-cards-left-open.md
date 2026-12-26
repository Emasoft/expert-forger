---
trdd-id: DXMSCXT5
title: Close what the closed cards left open
column: complete
status: archived
created: 2026-12-26T05:39:27+0100
updated: 2026-12-26T17:43:49+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: none
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-26T05:39:27+0100
implementation-commits: [08d6892, aa7acb6, eafb3c4, cbcda62, c264fbd, a8cf7b9, ce41260, 694e92e, 2d0b1d6, dd248d6, f55ea26]
---

# Close what the closed cards left open

## Problem
Found while the results of the 62 cards closed on 2026-12-26 were compared with their Problem and Design. Most fit; these points were named as left open by their workers, or fell between two of them.

1. HIGH. Way B of the exam cannot run: the guard (HDJ5GJ65) lets a worker write into a run only, and the folder of an examinee (GPNUBANV) lies beside the run. `hooks/scripts/guard_exec.py` refuses `forge/arm-<hex>/answers-a.md` to `forge-examinee`. Each stream passed its own tests, and no test ran both.
2. An examinee may read the keys: nothing refuses it `exam/questions.jsonl` (GPNUBANV asked to search the transcripts for other paths; a refusal is better than a search afterwards).
3. `ingest` prints the names of files and its notes ungated, and the audit ships them (Y9VCAOLH).
4. `allowed-tools` and `arguments` may be separated by spaces. `as_list` does not split them, so `validate` misses `Read Bash(*)` and a pasted `$file` (XQP8UEZ9).
5. A line break in a statement still makes lines of its own in `across.md`, `unconfirmed.md` and the four review sheets (ABUT76H8).
6. `check-plugin` and the audit do not name the parts of a plugin that can run code; only `scan` does (N8P2J4RQ).
7. AUDIT.md lists each picture as a gap of its own (1V6X21MP).

## Design
1. The guard lets an examinee write `answers-*.md` directly in a folder `arm-<8 hex>` beside a run, and nothing else there. A test hands out an exam and gives every path of the printed lines to the guard.
2. Inside a run an examinee reads packets, the sheet and its own answers only. The hook is called for `exam/` too.
3. `told()` for names and notes, in the output of `ingest` and in the audit.
4. Split at spaces outside brackets, for these two fields.
5. One function, one line for each statement, with the mark that the topic packets use. The ids of blocks stay as they are, so verdicts that were given still count.
6. Print them, and name them in the audit as parts that no check judged.
7. One line for all pictures. Beside these: disable-model-invocation also counts as set with yes, on and 1 (documented in skills.md), and the parts that can run code pass the gate before they are quoted.

## Acceptance
- [x] An exam that is handed out can be answered under the guard, and the test fails on the old guard
- [x] An examinee is refused the keys
- [x] Each of the points 3 to 7 has a test that fails on the old code

## Approval log

- 2026-12-26T05:39:27+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-26T06:18:58+0100 — column → dev by main-agent@expert-forger.
- 2026-12-26T07:39:10+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-26T17:43:49+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Notes

The refusal for an examinee covers the whole run, but Claude Code calls the hook for a Read only below sources/, packets/ and exam/ and for chunks.jsonl. So merged/, topics/, atoms.jsonl and out/ stay readable to an examinee who guesses the path: they hold knowledge, not keys, and would only help the baseline. Not widened, because every Read in a forge/ folder would then start Python.
Correction: commits aa7acb6 to c264fbd are each broken for Chinese, Japanese and Thai. A new constant took the name WORD, which norm() uses. The check of each commit alone ran test_edges and test_arms only and did not see it; the full suite did, and a8cf7b9 repairs it.
Added after the second review: a line in a source, a key page, a draft or an answer that looks like the head of one of our blocks (=== or ---, then a space) gets a space in front in packets and sheets (2d0b1d6). Before, a hostile source could add a block to a sheet, which then waited for a verdict. Open by design: until exam-grade moves the answers into the run, they lie in forge/arm-<hex>/, and only the random name hides that folder from the other arm. runs_code names what it recognises, and the first 20 scripts.
f55ea26: a carriage return, a form feed and the Unicode line separators count as the end of a line too, before the head of a block.
The test for the ends of a line was run on the code before f55ea26: it fails there for each of the nine signs.

## Result

The guard and the hand-out are now tested together: test_arms gives the printed lines to the guard, and fails on the old guard. Every point of the Problem has a test. Each of the 34 new calls and conditions was taken back alone in a copy: nine went unnoticed at first, all are noticed now, and the unbroken copy passes. All 645 tests pass on a24c7f4 with Python 3.15 and 3.9 on macOS. Not tried: an exam in a live session under the guard.

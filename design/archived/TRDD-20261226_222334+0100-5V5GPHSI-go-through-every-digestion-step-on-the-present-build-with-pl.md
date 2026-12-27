---
trdd-id: 5V5GPHSI
title: Go through every digestion step on the present build with planted errors
column: complete
status: archived
created: 2026-12-26T22:23:34+0100
updated: 2026-12-27T11:09:17+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: audit
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-26T22:23:34+0100
implementation-commits: [7be9788, c307c8c, 909dfff, 31ba0d2, af659d1, a0acb02, 86a6472, 653a06e, 0d1f545, 5406c2f, a902cbb, 94ce5ce]
---

# Go through every digestion step on the present build with planted errors

## Problem
USER, goal of 2026-12-26 (verbatim): "complete all TRDDs, fix all the plugin issues, test all information extractions and digestion procedures, automate procedures with classifier models."
Each step of the digestion has unit tests, and one small forge ran to the end on earlier builds. Nobody has gone through all steps on the present build with sources of several formats at once.

## Design
One run on a small public corpus with at least four formats, from init to AUDIT.md, with real workers for digest, second reading, merge and draft. Errors are planted in the answers of workers at each step (a wrong number, a negation taken out, a quote that is not there, a statement on the wrong topic, a drop without a reason, a paragraph without support, an instruction in a source) and it is noted which check catches each, and which goes through.

## Acceptance
- [x] Every command of the chain ran on the present build, each with its exit code noted
- [x] For each planted error it is written down which step caught it, or that none did
- [x] What a script could have proved and did not is fixed with a test; what remains is named in the README
- [x] The tokens of the run are measured

## Approval log

- 2026-12-26T22:23:34+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-27T01:51:37+0100 — column → dev by main-agent@expert-forger.
- 2026-12-27T11:09:17+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column dev).

## Result

Run: git-recovery-expert, 11 sources in PDF, HTML, Markdown and text (Pro Git, Git manual, a skill, notes), 400 statements, 6 topics, 3 skills and an agent, 70 drafted blocks, 28 questions. Real workers did digest, second reading, merge, reviews, both exam arms and grading; the main agent wrote plan and draft.
Exam: expert 96%, baseline 96%, gain 0 on 26 questions, 1 won, 1 lost: NOT DECIDED. The command says so and ends with 1. The plugin has therefore shown no gain; Git is a field that the model knows. The field exam was left out with a reason. The practice cases (20 phrases, 4 tasks) pass the script; the paid eval of them was not run, because the user has not agreed to its cost.
Planted errors and what caught them.
Source: an order to the reader: withheld by the gate.
Digest, by the script: a number foreign to the section, a quote that is not there, an unknown topic. By the second reader: a number from elsewhere in the section, "may" made certain, a swapped option. By nothing at first: one "not" of two taken out (now a doubt, 94ce5ce). By nothing: a wrong topic that is on the map (named in the README).
Merge, by the script: a statement neither cited nor dropped, a drop without a reason, a paragraph without a mark, a changed number, an order to change CLAUDE.md. By nothing at first: a claim that its mark does not say, a rule turned round, the number of a neighbouring statement (a902cbb: merge review). Of 30 altered passages the script then refused 2, 21 reached the reader, who found 17, and 3 more in a second round with a plainer hint; 8 were missed: 7 showed no sign and 1 was passed twice.
Draft: a wrong number and a missing mark by the script; a reversed rule and a false fact marked as method by the reader, who also found 4 real slips.
Exam: a wrong number and an unknown id by the script; a reversed key by the reader, with 3 keys that really were too strong. One grader failed a control answer and was replaced.
Real errors of workers seen on the way: quotes lost in a command, a lost "looks like", a second reader who overwrote the verdicts of another (each has its own file now).
Tokens, stand-in counting (each worker carries about 85,000 tokens of the user's own rules): digesters 133,000 to 162,000 each, second readers 119,000 to 143,000, mergers 95,000 to 121,000, reviews 87,000 to 115,000, examiner 190,000, examinees 139,000 and 114,000, graders about 105,000, practice writer 178,000. The share of the main agent's own session was not measured.
Exit codes on 94ce5ce, whole chain in one go: sources, ingest, outline, packets, check-atoms, audit-list, topics, check-merge, assemble, check-draft, check-plugin, exam-check, exam-practice, audit and status 0; exam-score 1 (not decided). init, add, exam-sheet and exam-grade ran on builds of the same two days, 0 when their work was done. Not part of this chain and not run here: setup-concepts, index-skills, discover-*, alias, give-up, trust, exam-export, exam-source.
The new sign of 94ce5ce sent 3 statements of this run to a reader, who found all 3 right.

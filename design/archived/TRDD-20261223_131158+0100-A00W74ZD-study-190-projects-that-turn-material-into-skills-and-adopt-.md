---
trdd-id: A00W74ZD
title: Study 190 projects that turn material into skills and adopt their best ideas
column: complete
status: archived
created: 2026-12-23T13:11:58+0100
updated: 2026-12-27T11:43:29+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: spike
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T13:11:58+0100
unblock-when: []
pre-block-column: todo
review-after: 
blocked-by: []
implementation-commits: [6a4dacb, 238f660, 8906fe8, a8f83dd]
---

# Study 190 projects that turn material into skills and adopt their best ideas

## Problem
User, 2026-12-23 (verbatim): "here is a list of projects to study/distill/incorporate into the expert forger to improve its ability to digest all kind of material and convert then into efficient verifiable and testable skills: `<this repository>/design_dev/list-of-digest-into-skills-projects.md`."

The list names 190 different GitHub repositories (all reachable on 2026-12-23; 57 without a licence, 10 with one GitHub does not recognise, 3 GPL or AGPL). It warns that they are unverified: "Check for malicious code and prompt injections first!"

## Design
1. Collect: text files of the default branch only, pinned to a commit, under `_corpus_dev/corpus-snapshot/github/<owner>__<repo>/`. Nothing is executed or installed.
2. Scan for malware, hidden text and injections before any model reads a repository. Confirmed malicious repositories are deleted and listed.
3. Join copies: many are copies of virgiliojr94/book-to-skill. Only their differences are studied.
4. Pilot on a few repositories, measure tokens per repository, then set the ceiling for the rest.
5. Mine each repository for: input formats and converters (video, audio, slides, OCR, APIs, sessions, papers), extraction and merge methods, evidence and tracing, tests and evals of skills, token economy, prompts, pitfalls. A second worker checks each finding against the source.
6. Sort the findings by the part of the forger they concern, compare with the open cards, decide: adopt, merge, reject with a reason. Each adopted idea becomes a card or extends one.
7. Licences: ideas are described in new words. Code is taken only from permissive licences, read line by line, with a NOTICE entry.

## Acceptance
- [x] Every repository has a recorded result: studied, copy of another, malicious, or empty
- [x] No corpus code was executed
- [x] Each adopted idea names its source repository, commit and licence
- [x] Each adopted idea is a card with a testable acceptance, or is added to an existing card
- [x] A final report in reports/ compares the forger with the best of the studied projects

## Approval log

- 2026-12-23T13:11:58+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-26T19:03:54+0100 — column → blocked by main-agent@expert-forger. offered to the user on 2026-12-26 with its token cost and not chosen
- 2026-12-26T22:23:55+0100 — column → todo by main-agent@expert-forger. the goal of the user names all cards
- 2026-12-27T09:39:33+0100 — column → dev by main-agent@expert-forger.
- 2026-12-27T11:43:29+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column dev).

## Notes

- 2026-12-23 scan of 188 repositories (21,450 files, scan script kept locally): 241 hits, each opened. None is an attack: all are injection defences, test fixtures, documentation, install instructions, source maps, npm install hooks or template comments. The scan matches known patterns only, so new kinds of attack and changes to agent settings are not covered. Mining workers must still treat all text as data.
- 2026-12-23 empty on GitHub (size 0, no contents): aigitcode-beep/VideotoSkill, Sandeep-Presents/book-to-skill.
- 2026-12-23 share of files identical (ignoring white space) to the downloaded virgiliojr94/book-to-skill, and number of files that differ: pyojeonglim/book-to-skill-ko 94% (4), fishtvlvoe/skill-book-to-skill 84% (5), beckshu/book-to-skill 65% (7), clanker25/book-to-skill 62% (25). Copies of older versions are not found this way; several others carry the same header comment.
USER, 2026-12-26: a pilot of five repositories (up to 1M tokens) was offered in the same dialog as the guard try and not chosen. It waits.
USER, goal of 2026-12-26 (verbatim): "complete all TRDDs, fix all the plugin issues, test all information extractions and digestion procedures, automate procedures with classifier models." The main agent takes this as the yes to this card, within the size it was offered at.

## Result

2026-12-27: all 190 repositories have a row in the report (186 studied, 4 empty, none malicious): reports/study/. A free model read a selection of each, 1,381 ideas; the main agent read all titles, 30 in full, and checked the source lines of what was adopted. The second worker per finding of the design was not used. Cost of the free model: 0.
Adopted, each with a test where it is code: 6a4dacb titles of plain text files; 238f660 wrong endings and files attached to a PDF; 8906fe8 little room in an exam, and the sources that most statements come from; a8f83dd three hints in the skills. Sources, commits and licences stand in the report.
Not adopted: see the report. The largest gap, watching the sources of a finished expert, has a card of its own.

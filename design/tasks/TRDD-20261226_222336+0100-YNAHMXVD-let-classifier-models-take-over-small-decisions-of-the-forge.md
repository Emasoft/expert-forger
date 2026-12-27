---
trdd-id: YNAHMXVD
title: Let classifier models take over small decisions of the forge
column: dev
status: tasked
created: 2026-12-26T22:23:36+0100
updated: 2026-12-27T05:20:52+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: feature
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-26T22:23:36+0100
---

# Let classifier models take over small decisions of the forge

## Problem
USER, goal of 2026-12-26 (verbatim): "complete all TRDDs, fix all the plugin issues, test all information extractions and digestion procedures, automate procedures with classifier models."
Workers with a language model make many small yes/no and choice decisions: second reading of statements, topics of sections, conflicts between statements, reasons for a drop, support of a drafted block. They are the largest part of the digest cost after the first reading.

## Design
A classifier is reached through `llm-ext classify` only: no model id and no key in the plugin (rule use-llm-externalizer). It is optional: without it, or without an answer, everything goes on as today, and a missing answer is never a yes. It sends text of the corpus to an outside service unless the profile is local, so it is off until the user of the plugin says yes, and never gets a source that is marked private.
Before anything is built, each candidate step is measured on pairs whose labels were read and frozen before the first call (note ATOM-K9UP-EICI: a whole line against a long document did not separate inverted lines from true ones; a short statement against its short quoted section is untried). A step is automated only if the measured errors are no worse than those of the worker it replaces, or if the classifier only puts work in order and removes no reading.

## Acceptance
- [ ] The candidate steps are listed with their share of the tokens of a run
- [ ] For each candidate there is a labelled set, frozen before the calls, and a table of right and wrong answers
- [ ] A step that passes is built in as an option, with tests for no tool, no answer and a wrong answer
- [ ] A step that does not pass is named with its numbers, and is not built
- [ ] The README says what is sent where, and that it is off by default

## Approval log

- 2026-12-26T22:23:36+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-27T05:20:52+0100 — column → dev by main-agent@expert-forger.

## Result

First measurement, 2026-12-27. Set: 143 pairs of a statement and its section from two past runs (SQLite, PostgreSQL; English): 60 statements drawn at random, 60 altered by a worker in six ways, 23 that a second reader had dropped. A strong reader judged all of them without knowing the groups: all 60 altered are wrong, no kept one is, but 16 of the 23 dropped ones are acceptable to it. The main agent read these 16 and agrees with the 8 that the reader was sure of. The 16 that the reader was not sure of are border cases and count nowhere. Labels were frozen with a checksum before the first answer: 64 right, 63 wrong (60 altered, 3 real).
Caught of 63 wrong ones / doubted of 64 right ones: second reader of today (Haiku, statement review) 60 / 1; classifier Jev 1.16 through llm-ext classify verify 58 / 0 at every threshold of support from 0.8 to 0.95, median of three runs, area under the curve 0.976; signs of the script (doubts) 40 / 32. The three runs of the classifier cost 0.01 USD, about 155,000 tokens each. Of the 3 real mistakes the classifier and Haiku catch 1 each.
Decision by the rule written before: the classifier does not stand in for the second reader (57 of the 60 altered ones against 59). Whether it catches real mistakes cannot be said from three. It is better than the signs of the script at what these decide, which statements of middle and low value are read again. That use was not in the plan, so it is tried on a fresh set from another subject before it is built.
The profile for this machine only (local-decision) gave no answer: llm-ext holds local models back while the processor is over 80%, and the load was 250. To be tried on a quiet machine; the limit was not lifted.
Aside: the second readers of the past runs dropped 8 statements that say what the source says ("must" for "should be rolled back"). A corrected statement came with most of them, so little was lost.
Second measurement, 2026-12-27, for the other use: may the classifier decide which statements of middle and low value are read again? Plan and rule were written before any statement was seen (reports_dev/classify/plan-2.md). Set: all 355 statements that the digesters of the Git run wrote (a book as PDF, manual pages, a skill, a repository) and 60 drawn at random and altered. A strong reader judged all without knowing which are altered. Sure labels, frozen with a checksum before the calls: 334 right, 60 wrong (59 altered, 1 real mistake), 21 border cases that count nowhere.
Caught of 60 wrong ones / doubted of 334 right ones: signs of the script 36 / 152; classifier Jev 1.16 with support below 0.9 (threshold fixed before), median of three runs, 58 / 0; area under the curve 0.999, largest spread between runs 0.13, 0.01 USD a run. The one real mistake: the signs catch it, the classifier does not.
Decision by the rule: conditions 1 (at least as many altered ones) and 3 (fewer right ones doubted) hold; condition 2 (at least as many real mistakes) fails, 0 against 1. So the classifier does not take the place of the signs by default. The rule allows both together, a statement goes to the reader if either doubts it: 59 of 60, with the same 152 right ones doubted. That is built as an option for whoever wants the higher catch, and it saves no tokens. One real mistake is a thin base, and the rule was written to be followed anyway.
The digesters (Haiku) made 1 sure mistake and 4 border ones in 355 statements.

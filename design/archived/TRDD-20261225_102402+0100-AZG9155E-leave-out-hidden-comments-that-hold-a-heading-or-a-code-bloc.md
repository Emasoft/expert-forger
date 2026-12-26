---
trdd-id: AZG9155E
title: Leave out hidden comments that hold a heading or a code block
column: complete
status: archived
created: 2026-12-25T10:24:02+0100
updated: 2026-12-26T04:09:48+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: none
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-25T10:24:02+0100
implementation-commits: [e461b24]
---

# Leave out hidden comments that hold a heading or a code block

## Problem
Severity low. Left open by TRDD-LM4RMNK5. A comment that starts its line and holds a heading or a code block stays in the text of the corpus, although Markdown hides it from a reader. False knowledge can stand there. Since a6f6ed4 the gate reports and labels such a place, but the digest still reads it.

## Design
A heading or a fence ends the search for the arrow, because a stray sign must not take whole chapters with it. A comment that starts its line is no stray sign: there the search could go on up to a limit of length, or the withheld part could be shown to the user before it is read.

## Acceptance
- [x] A hidden comment with a heading in it gives no chunk, or the run stops and asks
- [x] A stray sign amid a sentence still costs no chapter
- [x] The texts of the study corpus lose nothing that a reader of the page sees

## Approval log

- 2026-12-25T10:24:02+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-26T02:27:07+0100 — column → dev by main-agent@expert-forger.
- 2026-12-26T02:27:12+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-26T04:09:48+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

By the report of the worker (2026-12-25): A comment that starts its line is now removed up to 20000 characters even with headings or code inside, and no line inside it opens a code block. test_read.HiddenComments: two tests failed before; all three pass. On installed docs (45560 files) 62 differ; the newly removed comments I listed all start their line and are hidden by Markdown.
It left open: test_ingest.Gate.test_comment_signs_in_code_and_far_apart_are_text now FAILS: it expects the old behaviour (change in docs). The 20000 limit is my choice.
Repaired after an independent review: Reproduced: an HTML page lost everything from a literal '<!--' to the '-->' inside a code block, leaving an orphan fence. clean(), drop_comments() and code_spans() now take a markdown flag, and ingest sets it only for .md, .mdx, .markdown, .ipynb and .adoc. New test SignsThatAreShown (through ingest) failed on the pre-fix state and passes now. The existing test for a hidden comment with a heading in Markdown still passes.
On 7,076 study documents 38 give another text; the 14 largest changes were looked at and are hidden comments that no reader sees. The other 24 were only counted.
Correction: all 38 changed study documents have been looked at now. Each lost only comments that no reader sees.
Correction: the old tests named above were corrected in e461b24; all tests pass.

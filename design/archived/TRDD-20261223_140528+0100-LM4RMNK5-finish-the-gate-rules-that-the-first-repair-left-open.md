---
trdd-id: LM4RMNK5
title: Finish the gate rules that the first repair left open
column: complete
status: archived
created: 2026-12-23T14:05:28+0100
updated: 2026-12-25T09:43:48+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T14:05:28+0100
priority: 1
implementation-commits: [0b59f72, f3c516a, a6f6ed4]
---

# Finish the gate rules that the first repair left open

## Problem
Found in review of 75a8953. (1) A stray `<!--` in prose, followed by plain paragraphs and a later `-->`, still deletes the text between them, and no finding reports it. (2) An unclosed code fence turns withholding off for the rest of a source. (3) A quoted password without a digit is kept. (4) The pattern for assigned secrets has unbounded lookaheads.
Security, from TRDD-BEEO804N: in .txt files and files without ending a title above ~~~~ still counts as the start of code, so the gate only labels an attack behind it. Only .rst and .rst.txt are repaired. The format side is in TRDD-D0WFA2RN.

## Design
Comments end at a blank line or 2,000 characters; removed length is reported. An unclosed fence is prose for the injection check. Quoted values need no digit. Lookaheads get a limit.

## Acceptance
- [x] A regression test for each of the four cases fails on 75a8953

## Approval log

- 2026-12-23T14:05:28+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-25T03:55:01+0100 — column → dev by main-agent@expert-forger.
- 2026-12-25T03:55:07+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-25T09:43:48+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

0b59f72 covers the four cases and the fifth from TRDD-BEEO804N, the title underlined with tildes. Cases 1, 2, 3 and 5 gave a wrong result on 75a8953. For case 4 the old pattern took 0.58, 3.22 and 12.53 s for 1,000, 2,000 and 4,000 repeats; now it stays under 0.2 s.
Other than designed: a comment that starts its line may still run over blank lines and has no limit of length, because Markdown hides it from a reader too and false knowledge could stand there. Only one in the middle of a line has to end with its paragraph and within 2,000 characters. The gate reports how much it left out.
Compared with the gate before it on 7,077 study documents: 3 differ, each by one quoted placeholder that is now redacted. No other text is lost, and 21 passages are withheld as before.
f3c516a: 0b59f72 kept a comment behind a tag such as <div>, or behind another comment on its line, as text, although a reader of the page does not see it. Both are left out now. The 12.5 s above are for a made-up text of 4,000 repeats.
Known and left: a code block of tildes under a line of text no longer than the tildes, such as 'SQL:' above '~~~~', is taken for a title. Its last fence then opens a block, and comments behind it stay as text. Attacks behind it are still withheld.
a6f6ed4 corrects the note above on tildes: behind 'SQL:' and '~~~~' an attack between two such blocks was only labelled, not withheld. Tildes that can be read in two ways count as code only where both readings agree. A comment in <pre>, <script> or <style> is left out, and each comment sign whose text stays is reported and labelled: 39 of 7,077 study documents. A comment that starts its line and holds a heading or a code block still stays as text, now with that label.
Of the four tags that run over blank lines only three are treated so: a page shows the content of <textarea> to its reader, so a comment sign in it hides nothing.
Closed on 2026-12-25: the review of its last change named nothing in the code that is still open; the limits above stand.

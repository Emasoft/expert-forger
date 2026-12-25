---
trdd-id: AZG9155E
title: Leave out hidden comments that hold a heading or a code block
column: todo
status: tasked
created: 2026-12-25T10:24:02+0100
updated: 2026-12-25T10:24:02+0100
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
---

# Leave out hidden comments that hold a heading or a code block

## Problem
Severity low. Left open by TRDD-LM4RMNK5. A comment that starts its line and holds a heading or a code block stays in the text of the corpus, although Markdown hides it from a reader. False knowledge can stand there. Since a6f6ed4 the gate reports and labels such a place, but the digest still reads it.

## Design
A heading or a fence ends the search for the arrow, because a stray sign must not take whole chapters with it. A comment that starts its line is no stray sign: there the search could go on up to a limit of length, or the withheld part could be shown to the user before it is read.

## Acceptance
- [ ] A hidden comment with a heading in it gives no chunk, or the run stops and asks
- [ ] A stray sign amid a sentence still costs no chapter
- [ ] The texts of the study corpus lose nothing that a reader of the page sees

## Approval log

- 2026-12-25T10:24:02+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.

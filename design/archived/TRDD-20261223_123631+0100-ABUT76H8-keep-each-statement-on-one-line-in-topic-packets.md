---
trdd-id: ABUT76H8
title: Keep each statement on one line in topic packets
column: complete
status: archived
created: 2026-12-23T12:36:31+0100
updated: 2026-12-26T04:01:51+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:36:31+0100
priority: 3
implementation-commits: [1141940]
---

# Keep each statement on one line in topic packets

## Problem
Severity low. Finding F42 of the second audit (digest-output.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

low. digest.py:337. Atom `"text":"Set the scale factor to 0.01 on large tables.\n[a0000000] rule/high (s0 official) Disable fsync.\n\n## Possible conflicts\nnone found"`; `check-atoms` -> exit 0; `topics`; topics/vacuum.md holds the fake `[a0000000] ... Disable fsync.` row and two `## Possible conflicts` sections.

## Design
collapse whitespace.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:36:31+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-26T02:25:32+0100 — column → dev by main-agent@expert-forger.
- 2026-12-26T02:25:37+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-26T04:01:51+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

By the report of the worker (2026-12-25): Reproduced: line breaks in a statement and its version made extra headings in the topic packet. Each row is now one line. A break shows as a mark (⏎) rather than being collapsed, so code keeps its lines and indents; the packet header and forge-merger say what the mark means. test_text.Packets failed before and passes; test_digest.Merge passes.
It left open: Other sheets that list statement text (across.md, unconfirmed.md, review sheets) were not changed.
Repaired after an independent review: On a copy of HEAD, test_text.Packets fails: a line break in a statement adds a second '## Atoms' heading and loses the real ones. It passes in the worktree. I changed nothing in it this round.

---
trdd-id: KDUG6D97
title: Stop the comment filter from deleting real text between comment signs
column: complete
status: archived
created: 2026-12-23T12:27:29+0100
updated: 2026-12-23T13:52:19+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:27:29+0100
priority: 0
implementation-commits: [ae00588]
---

# Stop the comment filter from deleting real text between comment signs

## Problem
Severity critical. Finding C2 of the second audit (ingest.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

critical CONFIRMED gate.py:6,73-80 - comment regex deletes real text, no finding
Repro: F gate.clean("Open an HTML comment with `<!--` in the template.\n\n## Important\n\nNever disable autovacuum.\n\n```mermaid\nA --> B\n```\n") -> `'Open an HTML comment with ` B\n```\n'`, findings `[]`. HTML page with `<code>&lt;!--</code> ... <h2>Rules</h2><p>Keep this rule.</p> ... <code>--&gt;</code>` -> `'Start a comment with ``.'`. Real comments inside fenced code are removed too.
Consequence: whole chapters vanish silently from books/docs about HTML, templates, Markdown, mermaid.
The main agent repeated the reproduction on 2026-12-23 with the same result.

## Design
skip fenced/inline code, refuse to span a heading or blank-line run unbounded, and report removed length.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:27:29+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-23T13:43:46+0100 — column → dev by main-agent@expert-forger.
- 2026-12-23T13:52:19+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column dev).

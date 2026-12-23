---
trdd-id: A7HTYDVJ
title: Keep warnings, footnotes and form-wrapped pages when reading HTML
column: todo
status: tasked
created: 2026-12-23T12:29:51+0100
updated: 2026-12-23T12:29:51+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:29:51+0100
priority: 1
---

# Keep warnings, footnotes and form-wrapped pages when reading HTML

## Problem
Severity high. Finding H14 of the second audit (ingest.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED convert.py:31,84-94,141 - HTML/epub content dropped
- page wrapped in `<form>` (ASP.NET) with >200 chars outside: 4337 chars in, 332 out, main text gone.
- unclosed `<nav>` after >200 chars: rest of page gone.
- `<aside class="admonition warning">NEVER run this on production.</aside>` -> removed.
- epub `<aside epub:type="footnote">` -> removed.
No note in any case.

## Design
do not DROP form/aside (or only nav-like ones); compare output with scripts-only text ratio instead of the 200-char rule.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:29:51+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.

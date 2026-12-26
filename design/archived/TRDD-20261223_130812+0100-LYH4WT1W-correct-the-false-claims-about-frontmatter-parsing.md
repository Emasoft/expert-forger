---
trdd-id: LYH4WT1W
title: Correct the false claims about frontmatter parsing
column: complete
status: archived
created: 2026-12-23T13:08:12+0100
updated: 2026-12-26T04:07:27+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T13:08:12+0100
priority: 2
implementation-commits: [8317630]
---

# Correct the false claims about frontmatter parsing

## Problem
Severity medium. Finding M13 of the second audit (bundled-skills.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

false parsing claims
- parsing-techniques.md:119,321-336 says `---` in the body is safe. Run: `parse-frontmatter.sh s-dash.md secret` returns `from-body`; the awk body extraction drops the body `---` lines.
- parsing-techniques.md:260 `grep -c ... || echo "0"`: with no marker yields two lines, `[[: ... syntax error`, and the file passes as valid (run). NOTICE says this was fixed, only validate-settings.sh was.
-

## Design
stop the frontmatter at the second marker (awk); use `|| true`.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T13:08:12+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-26T02:48:23+0100 — column → dev by main-agent@expert-forger.
- 2026-12-26T02:48:29+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-26T04:07:27+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

By the report of the worker (2026-12-25): Reproduced: parse-frontmatter.sh returned 'from-body' for a field that stood only in the body. Every frontmatter and body command in plugin-settings, and the one in testing-strategies.md, now cuts at the second marker with awk; the explanations match. test_guides_a.Frontmatter (2 tests) failed before and passes now. The grep -c '|| echo' part was already fixed.

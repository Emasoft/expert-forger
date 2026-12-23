---
trdd-id: LYH4WT1W
title: Correct the false claims about frontmatter parsing
column: todo
status: tasked
created: 2026-12-23T13:08:12+0100
updated: 2026-12-23T13:08:12+0100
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
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T13:08:12+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.

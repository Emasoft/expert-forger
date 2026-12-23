---
trdd-id: DEYY0CXF
title: Discover and collect local and GitHub skills, agents and books against a knowledge map
column: complete
status: archived
created: 2026-12-23T00:34:50+0100
updated: 2026-12-23T03:14:39+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: feature
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T00:34:50+0100
implementation-commits: [2638cec, 3c6636a]
---

# Discover and collect local and GitHub skills, agents and books against a knowledge map

## Problem
Nothing searched the local machine or GitHub for skills, agents and .md knowledge, which is the main input the owner asked for. Coverage was met by one source of each kind, whatever it said. No artifact stated what the expert must know, so gaps could not be seen.

## Design
- `brief.json` and `map.tsv`: subject, audience, tasks, and the topics the expert must master, with priority and competency questions. Coverage is measured per topic.
- `discover-local`: ranks installed skills, agents and commands by relevance to the subject, newest plugin version only.
- `discover-github`: read-only `gh` search. `add-github`: shallow clone with hooks, symlinks, submodules and LFS off; records commit and licence.
- `add`: any file or folder, including books, with kind, date, version and licence.

## Acceptance
- [x] A local skill folder and a GitHub repository can be added with provenance in one command each
- [x] `outline` shows the corpus structure and token cost without printing its text
- [x] Coverage is reported per topic and source kind

## Approval log

- 2026-12-23T00:34:50+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-23T01:36:52+0100 — column → dev by user.
- 2026-12-23T03:02:35+0100 — column → testing by main-agent@expert-forger. implemented; acceptance not yet checked
- 2026-12-23T03:14:39+0100 — COMPLETE by main-agent@expert-forger. criteria met.

## Verification

PostgreSQL trial: one command each added a local skill (licence unknown, so facts only) and a folder of a GitHub repository (MIT, commit and date recorded, 36 files). Outline and topic coverage are tested. GitHub search depends on gh; without it the command reports UNAVAILABLE.

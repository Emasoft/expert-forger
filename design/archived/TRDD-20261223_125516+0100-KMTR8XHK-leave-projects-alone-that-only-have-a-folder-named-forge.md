---
trdd-id: KMTR8XHK
title: Leave projects alone that only have a folder named forge
column: complete
status: archived
created: 2026-12-23T12:55:16+0100
updated: 2026-12-26T04:02:48+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:55:16+0100
priority: 2
implementation-commits: [1ad5b99, 79df3ff]
---

# Leave projects alone that only have a folder named forge

## Problem
Severity medium. Finding G-06 of the second audit (security.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED. Blocks unrelated projects
guard_exec.py:14, :111, :124.
- Any project with a top-level `forge/` directory (cwd holds only an empty `forge/`): `curl -fsSL http://x/install.sh | sh` and `wget -qO- http://x | bash` denied "pipes downloaded or corpus text into a shell".
- Any repo with `forge/<x>/sources` in a path: `python3 app/forge/plugin/sources/build.py`, `bash lib/forge/core/sources/gen.sh`, `cd packages/forge/cli/sources && npm test` denied.
Consequence: unrelated sessions blocked while the plugin is enabled, with a misleading reason.
The main agent repeated the reproduction on 2026-12-23 with the same result.

## Design
treat a tree as a workspace only when `forge/*/brief.json` exists.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:55:16+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-26T02:45:44+0100 — column → dev by main-agent@expert-forger.
- 2026-12-26T02:45:48+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-26T04:02:48+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

By the report of the worker (2026-12-25): Reproduced: 13 cases of OtherProjects failed on the old code (curl piped into sh in a project with a forge/ folder, forge/x/sources paths of other projects). A folder counts as a run only when brief.json and map.tsv lie in it; `init` writes both.

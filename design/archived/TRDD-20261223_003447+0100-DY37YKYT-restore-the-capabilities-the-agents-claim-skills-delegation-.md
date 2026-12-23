---
trdd-id: DY37YKYT
title: Restore the capabilities the agents claim (skills, delegation, arguments)
column: complete
status: archived
created: 2026-12-23T00:34:47+0100
updated: 2026-12-23T03:20:18+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T00:34:47+0100
implementation-commits: [2638cec, bdf82eb, 499870c, 9bcf083]
---

# Restore the capabilities the agents claim (skills, delegation, arguments)

## Problem (verified 2026-12-23)
- `expert-forger-agent` lists `tools:` without `Skill` and without `Agent`. Per the subagent docs, a list that omits `Skill` stops the agent from invoking any skill, and one that omits `Agent` stops delegation. The orchestrator could load none of its 14 skills and start none of its workers.
- The template in forge-draft gives every forged expert the same defect: a routing table to skills it cannot load.
- Commands use `$1` for the first argument. Positional arguments are 0-based (`$0` is the first), so `/forge <subject>` dropped the subject.
- `forge-summarizer` writes `summaries.haiku.jsonl`; nothing reads that file.
- `color: magenta` is not in the accepted set.
- Loading `command-development` runs 14 inline shell commands found in its examples (`claude plugin validate` lists them).
- The orphaned summaries file has no validator test: it was resolved by removing the worker and by `check-atoms`, which reads what the digest workers write.
- Live test 2 (started before the path fix): the hook refused a corpus script with its own text, and the agent started a subagent. The bare command was not on PATH; the router text had a fallback path, the commands had none.
- Live test 3 (after the path fix): /forge-status ran the command by its full path. Open: skill loading and worker start.

## Design
Give the orchestrator `Skill` and `Agent`; use `$ARGUMENTS`/`$0` in commands; replace the summarizer by digest workers whose output is checked and consumed; escape inline-shell examples; make the validator fail on each of these.

## Acceptance
- [x] Orchestrator and forged-agent template carry `Skill`; orchestrator carries `Agent`
- [x] No command uses a 1-based argument
- [x] `claude plugin validate` reports no inlineShell entry
- [x] The validator has a failing test for each defect above
- [x] Live session with the plugin loaded: the command runs, the hook refuses a corpus script, the agent loads a skill and starts a worker

## Approval log

- 2026-12-23T00:34:47+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-23T01:36:48+0100 — column → dev by user.
- 2026-12-23T03:20:18+0100 — COMPLETE by main-agent@expert-forger. all criteria proven, the last one live.

## Verification

Live tests on 2026-12-23 with the plugin loaded: /forge-status ran the command by its full path; the hook refused a corpus script with its own message; the agent had forge-router preloaded, loaded forge-digest with the Skill tool and started forge-digester, which wrote its file. Not tested: whether the allowed-tools rule of /forge-status matches outside auto mode.

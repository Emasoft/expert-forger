---
trdd-id: P1S3DY3M
title: Give the forge command the same rules as the forger agent
column: complete
status: archived
created: 2026-12-23T11:49:48+0100
updated: 2026-12-24T12:01:38+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T11:49:48+0100
priority: 2
---

# Give the forge command the same rules as the forger agent

## Problem
`/forge` runs in the main conversation and loads only `forge-router`. The rules in `expert-forger-agent` (what the result is judged on, never read corpus files or packets, decide without the user when running as a subagent) do not apply there. In the trial the main model opened 22 lines of a packet, and the acceptance item "main model never reads raw corpus" of HI85RPPQ was ticked all the same.

## Design
Move the rules that hold for every run into `forge-router`; keep in the agent only what is specific to it. Let the guard hook refuse reading of `packets/` and `sources/` text outside the workers if the hook input identifies the agent.

## Acceptance
- [x] Router text alone carries every rule
- [x] No rule is stated twice
- [x] Reading a packet from the main conversation is refused or recorded

## Approval log

- 2026-12-23T11:49:48+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-24T11:34:28+0100 — column → dev by main-agent@expert-forger.
- 2026-12-24T12:01:38+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column dev).

## Notes

- 2026-12-24: all rules of a run stand in forge-router; a test holds the agent file and /forge free of rules of their own. /forge-audit and the four stage skills name the router, since they can start without it. The guard refuses corpus text (sources, packets, chunks.jsonl, the key pages of the exam) to everybody but the six workers it names, for Read, Grep and Bash. Replayed on the 131 Bash calls of the forger in the transcripts of the SQLite trial (session 1 is in there twice): the real reads of packets and chunks are refused, 10 calls, 6 different ones, nothing else. On 27,738 Bash calls of other projects the new guard decides like the old one. Live with haiku: main conversation and an Explore agent refused, forge-digester reads its packet and its statements pass check-atoms. Not tried live: the Grep tool, which that session did not have. Limits: a script file that opens a packet, or a copy of a packet elsewhere, is not seen; a run outside a folder named forge is not guarded.

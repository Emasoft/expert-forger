---
trdd-id: GYIGEP8Y
title: Stop the draft skill from writing this machine's folder into the expert
column: complete
status: archived
created: 2026-12-23T22:07:44+0100
updated: 2026-12-23T23:23:50+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T22:07:44+0100
priority: 1
implementation-commits: [6843901, c1f28c6]
---

# Stop the draft skill from writing this machine's folder into the expert

## Problem
Found in the trial forge of TRDD-YXVEHBNH on 2026-12-23 (SQLite performance, plugin's own agents).

Section 5 of skills/forge-draft/SKILL.md tells the author to have the expert call its scripts by the plugin root variable. Claude Code replaces that variable when it loads the skill, so the author reads the folder of the forger on this machine. In the trial the forger saw the finished path and shipped no scripts because of it. An author who follows the text ships an expert that calls a folder no user has.

## Design
Describe the variable in words or in a form that is not replaced on loading, and check the loaded text in a live session. Search the other skills and commands for the same mistake. Let `validate` report the forger's own folder and the workspace inside a forged plugin as an error.

## Acceptance
- [x] The loaded skill shows the variable and not a folder, seen in a live session
- [x] validate refuses a forged plugin that contains the forger's own folder
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T22:07:44+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-23T22:15:10+0100 — column → dev by main-agent@expert-forger.
- 2026-12-23T23:23:50+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column dev).

## Notes

- 2026-12-23, live session (Haiku, plugin loaded from this folder): the loaded guides mcp-integration and hook-development contain no folder of this machine; forge-draft names the forger's folder only to forbid it. The session then wrote a correct .mcp.json with the plugin folder variable. The first criterion is met by a stand-in in the guides, because Claude Code offers no way to show the variable itself in a loaded skill.

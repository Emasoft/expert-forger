---
trdd-id: FY3FVSUG
title: Update the address of the GitHub MCP server
column: todo
status: tasked
created: 2026-12-23T13:08:21+0100
updated: 2026-12-23T13:08:21+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T13:08:21+0100
priority: 3
---

# Update the address of the GitHub MCP server

## Problem
Severity low. Finding L1 of the second audit (bundled-skills.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

GitHub MCP URL differs from the docs
- server-types.md:177, examples/sse-server.json:6 `https://mcp.github.com/sse`. Not the URL at mcp:731, `https://api.githubcopilot.com/mcp/` over HTTP (old URL not tested).

## Design
use the documented one.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T13:08:21+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.

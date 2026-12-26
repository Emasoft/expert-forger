---
trdd-id: FY3FVSUG
title: Update the address of the GitHub MCP server
column: complete
status: archived
created: 2026-12-23T13:08:21+0100
updated: 2026-12-26T04:07:43+0100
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
implementation-commits: [8317630]
---

# Update the address of the GitHub MCP server

## Problem
Severity low. Finding L1 of the second audit (bundled-skills.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

GitHub MCP URL differs from the docs
- server-types.md:177, examples/sse-server.json:6 `https://mcp.github.com/sse`. Not the URL at mcp:731, `https://api.githubcopilot.com/mcp/` over HTTP (old URL not tested).

## Design
use the documented one.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T13:08:21+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-26T02:33:50+0100 — column → dev by main-agent@expert-forger.
- 2026-12-26T02:33:57+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-26T04:07:43+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

By the report of the worker (2026-12-25): mcp.github.com/sse stood in server-types.md and sse-server.json. The GitHub entry is now in http-server.json as type http at https://api.githubcopilot.com/mcp/ with a token header, as the current MCP page shows. test_guides_a.Mcp failed before and passes now.
It left open: Neither address was contacted. I removed my first FY3FVSUG line from /tmp/ef-fan/docs-a/log (its JSON edit had not applied and its test failed); the remaining line replaces it.

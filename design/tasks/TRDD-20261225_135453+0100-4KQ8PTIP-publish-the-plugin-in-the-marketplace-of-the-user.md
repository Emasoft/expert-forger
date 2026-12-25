---
trdd-id: 4KQ8PTIP
title: Publish the plugin in the marketplace of the user
column: todo
status: tasked
created: 2026-12-25T13:54:53+0100
updated: 2026-12-25T13:54:53+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: infra
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: none
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-25T13:54:53+0100
---

# Publish the plugin in the marketplace of the user

## Problem
USER, 2026-12-25 (verbatim): "why are you so slow? parallelize and fan out subagents with workflows. but complete this plugin and publish it!!!!"
The plugin has no remote. The other plugins of the user are public repositories Emasoft/<name>, listed in Emasoft/emasoft-plugins.

## Design
This order lifts the standing rule "never push" for this release. The open cards are fixed in eight parallel worktrees, reviewed and merged. Then: all tests, the strict check, the CPV validation, a search of the history for secrets and private data, a changelog, a workflow that runs the tests on Linux, macOS and Windows. Then the repository Emasoft/expert-forger is made public, a release is tagged, and an entry goes into Emasoft/emasoft-plugins. Last, the plugin is installed from the marketplace into an empty home folder and tried.
What a public reader must know stands in the README: what was tried, what was not, and what costs money.

## Acceptance
- [ ] Every open card is done, or named in the README or on the board as open
- [ ] All tests, the strict check and the official validator pass on the commit that is published
- [ ] No secret, address, user name or path of this machine is in the published files or their history
- [ ] The tests pass on GitHub on Linux, macOS and Windows, or the README says where they do not
- [ ] The plugin can be installed from the marketplace into an empty home folder, and its commands run there

## Approval log

- 2026-12-25T13:54:53+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.

---
description: Forge an expert agent plugin from books, docs, skills, repositories or a subject
argument-hint: "<subject or paths> [what the expert must do]"
---

Forge an expert plugin for this request: $ARGUMENTS

Load the `forge-router` skill and follow its loop in this conversation. If a workspace for this subject exists under `./forge`, resume it. If the request leaves open what the expert must be able to do, and that changes the knowledge map, ask one short question before you start.

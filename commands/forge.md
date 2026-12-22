---
description: Forge an expert-agent plugin from a subject or corpus path
argument-hint: <subject-or-corpus-path> [plugin-name]
allowed-tools: ["Read", "Write", "Edit", "Grep", "Glob", "Bash", "WebSearch", "WebFetch"]
---

Forge an expert plugin for: $1 (plugin name: $2; if empty, derive a kebab-case name from the subject).

Use the expert-forger-agent. Start with the forge-router skill to classify the request and pick the entry stage, then run the loop: SEARCH -> INGEST -> SECURITY GATE -> CHUNK -> INDEX -> DECIDE -> DRAFT -> VERIFY -> VALIDATE -> AUDIT. Write the result under `./forge/out/<plugin-name>/` and finish with AUDIT.md.

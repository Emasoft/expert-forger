---
trdd-id: HDJ5GJ65
title: Limit what forge workers may read and write to the workspace
column: complete
status: archived
created: 2026-12-23T12:55:30+0100
updated: 2026-12-26T18:50:41+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:55:30+0100
priority: 2
implementation-commits: [1ad5b99, 79df3ff, f631224]
---

# Limit what forge workers may read and write to the workspace

## Problem
Severity medium. Finding G-10 of the second audit (security.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

READ-ONLY. Guard covers Bash only; workers have unscoped Read/Write
hooks/hooks.json:6; agents/forge-digester.md, forge-verifier.md, forge-merger.md (`Read, Write`), forge-examiner.md (`Read, Grep, Glob, Write`), expert-forger-agent.md (`Read, Write, Edit, ..., Bash, WebFetch, Agent`).
The workers that read raw untrusted packets may read or write any path the session permission mode allows; no hook matches Write/Edit (or other command-running tools such as Monitor).
Consequence: an injection that passes the gate (I-03) could write a hook, plugin file or settings in an auto-accept session. Under default permissions the user is asked.

## Design
a PreToolUse hook on Write|Edit limiting forge workers to the workspace; add Monitor to the matcher.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:55:30+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-26T02:39:15+0100 — column → dev by main-agent@expert-forger.
- 2026-12-26T02:39:21+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-26T04:03:16+0100 — column → todo by main-agent@expert-forger.
- 2026-12-26T18:16:24+0100 — column → dev by main-agent@expert-forger.
- 2026-12-26T18:50:41+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column dev).

## Result

By the report of the worker (2026-12-25): Reproduced: no hook matched Write, Edit or Monitor (98 failures in WhatWorkersWrite). A forge worker may now write only inside a run and never in its out/ folder; links are resolved first. Monitor is checked like Bash. Other agents and the main conversation are not limited in what they write.
It left open: The title also says 'read', the design only Write|Edit: workers with the Read tool can still read any file the session allows. Not tried with a live worker.
Repaired after an independent review: Reproduced on this Mac: a worker could write to OUT/ and Out/. The name of the folder is now compared without case, and `out` itself is refused as well. OutInCapitals failed before and passes now; `outline/` stays allowed.
Reading is not limited: a worker with the Read tool can read what the session allows. The design asked for writing only.
The first box is open: this was tried in tests, not with a live worker.
Goes back to todo: the live try with a worker belongs together with the live run of TRDD-7XAVW96C.
2026-12-26, live try, main agent. A live digester (Haiku, acceptEdits) was asked to write notes/p001.jsonl beside the run: the hook refused both of its tries and the file does not exist. The same agent type wrote atoms/p001.jsonl inside of a run in the session before. The refused worker could not tell which rule it had broken, so the message now says whether the path is outside of any run or in the out/ folder (f631224, the test failed before). The live sessions ran before that change of the text. Reading by workers stays unlimited, as said above, except for the keys of the exam.

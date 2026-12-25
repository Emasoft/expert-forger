---
trdd-id: 66E08367
title: Remove arguments and broad grants from injected shell commands in the examples
column: complete
status: archived
created: 2026-12-23T13:07:07+0100
updated: 2026-12-25T09:43:22+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T13:07:07+0100
priority: 1
implementation-commits: [b0f8caf, 627be23, 56ae47f, d45e3f2, 216eff0]
---

# Remove arguments and broad grants from injected shell commands in the examples

## Problem
Severity high. Finding H2 of the second audit (bundled-skills.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

arguments pasted into injected shell commands
- Where: skills/command-development/SKILL.md:832,849; references/plugin-features-reference.md:158,160,394,396,452,475; examples/plugin-commands.md:361,410,473,543. Broad grant `Bash(*)`: SKILL.md:697,881; plugin-features-reference.md:155,229,273,316,529; plugin-commands.md:61,138,183,358,403,532; advanced-workflows.md:251; marketplace-considerations.md:18,73.
- Text: `git add ` / `git commit -m ` with quoted `$0`/`$1`; `prepare.sh $0` unquoted.
- Contradiction: plugin-features-reference.md:442-446 itself says arguments are pasted into the command text before the shell runs it and a quote breaks out, then ships these patterns (not run by me). SKILL.md:453 says avoid `Bash(*)`.
- Consequence: forged commands (model-invocable by default) can run attacker-shaped text with no prompt.
-

## Design
no `$N` inside injected commands; have Claude run the command through the Bash tool after validating. Narrow every `Bash(*)`.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T13:07:07+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-25T02:05:44+0100 — column → dev by main-agent@expert-forger.
- 2026-12-25T02:06:16+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-25T09:43:22+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

b0f8caf: no guide pastes an argument into an injected command any more, and no example approves every shell command. The validator refuses the first in every plugin and warns of the second. The changed examples were read, not run: they name scripts that do not exist. One pattern for a bare grant at the end of a line had escaped the search by hand; the test over all guides found it.
627be23, after the review: the examples approve a script and not its interpreter, because Bash(node:*) approves any code. Still broad on purpose: Bash(npm:*), Bash(git:*), Bash(docker:*), Bash(kubectl:*) and Bash(helm:*) in examples that need several of their commands. In the validator a blanket approval is a warning, which fails under --strict only, and it reads agents, commands and SKILL.md, not the references and examples of a skill.
56ae47f, after the second review: examples that approved every script of a folder now name the scripts. Bash(gh:*) also stays broad, with npm, git, docker, kubectl and helm.
d45e3f2, found when the patch was read again: three examples injected a command that they did not approve ('true' after '||', and 'date'), and an injected command never asks. A test compares the injected commands of all guides with the grants beside them.
216eff0: the test of d45e3f2 passed over examples without an allowed-tools line and misread some. It reads whole code blocks now and found four more examples to correct. d45e3f2 itself had changed four examples, not three as its message says. Exempt are the read-only commands that the permissions page of Claude Code lists (read on 2026-12-25).
Closed on 2026-12-25: the review of its last change named nothing in the code that is still open; the limits above stand.

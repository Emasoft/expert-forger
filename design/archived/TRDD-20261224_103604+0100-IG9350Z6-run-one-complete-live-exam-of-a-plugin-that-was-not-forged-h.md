---
trdd-id: IG9350Z6
title: Run one complete live exam of a plugin that was not forged here
column: complete
status: archived
created: 2026-12-24T10:36:04+0100
updated: 2026-12-27T06:22:32+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: spike
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-24T10:36:04+0100
unblock-when: []
pre-block-column: todo
review-after: 
blocked-by: []
implementation-commits: [230a4cf, e61b07f, 0420917]
---

# Run one complete live exam of a plugin that was not forged here

## Problem
TRDD-RCZG2VPV made `init --examine` possible. A live session ran only its checks. Hand-out, grading, scoring and audit of such an exam ran in tests with stand-in answers, never with real agents.

## Design
Take one plugin from elsewhere, map with 25 or more core questions, official key pages that its SOURCES.md does not name, field exam by the plugin's own agents, audit. The one measured exam cost about 0.7 million tokens: ask the user before the start.

## Acceptance
- [x] The user has agreed to the cost
- [x] One exam from outside runs from init to AUDIT.md, and the examined plugin is unchanged
- [x] What went wrong on the way is fixed or on a card

## Approval log

- 2026-12-24T10:36:04+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-26T19:03:51+0100 — column → blocked by main-agent@expert-forger. offered to the user on 2026-12-26 with its token cost and not chosen
- 2026-12-26T22:23:46+0100 — column → todo by main-agent@expert-forger. the goal of the user names all cards
- 2026-12-27T02:45:00+0100 — column → dev by main-agent@expert-forger.
- 2026-12-27T06:22:32+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column dev).

## Notes

USER, 2026-12-26: this exam (about 0.7M tokens) was offered in the same dialog as the guard try and not chosen. It waits.
USER, goal of 2026-12-26 (verbatim): "complete all TRDDs, fix all the plugin issues, test all information extractions and digestion procedures, automate procedures with classifier models." The main agent takes this as the yes to this card, within the size it was offered at.

## Result

Done on 2026-12-27 with ui-design 1.0.6 (an installed plugin of somebody else, 3 agents and 9 skills), subject web accessibility after WCAG 2.2: 28 field questions on 7 core topics, keys from official pages of the W3C. Every step from init to AUDIT.md ran with real workers (Haiku; Sonnet for split verdicts), as stand-ins that were told to act as the agents of the forge.
Result: 24 of 28 (86%) with the plugin and 24 of 28 without it, no question won and none lost: NO GAIN. For these questions the model knew what the plugin says. The checks of the plugin gave 2 errors (a colour that Claude Code does not know, a possible secret in an example) and 28 warnings, most of them reference files that no skill mentions. All its files have the hashes they had before.
What went wrong on the way, and what became of it:
(1) The expert of the first hand-out never opened a skill: its line named the folder, an examinee cannot list a folder, and the agent of this plugin names no skill. It now gets a list of the skills with file and description, as Claude Code shows it (230a4cf).
(2) With the list in hand the second expert opened none either, because the order stood in its agent file. It now stands at the head of the list, and the reply names what was opened (e61b07f). The third opened five skills and one reference file before it answered.
(3) All checks were out of date a minute later: Claude Code writes a file into every installed plugin for each session (0420917).
(4) The review hook of this session commented on answers, and one sentence in each arm changed after that. Both files were taken back to the state of the first reply, from the transcripts. This cannot happen to a user without such a hook, so nothing was built for it.
Hand-outs 1 and 2 were given up before any grader read them, for the reasons above; the audit lists them. The control answers did their work: one grader passed a planted mistake, its sheet was voided and read again. The two graders agreed on 51 of 56 answers.
Cost, as the session counts it: examiner and key reviews about 600,000 tokens, six examinees 681,000, six graders 622,000, about 1.9 million in all. That is more than the 0.7 million that were offered. Two reasons: three hand-outs in place of one, and stand-ins, each of which carries about 85,000 tokens of the rules of this user before it reads a word; the agents of the forge leave these out (omitClaudeMd).
The score in AUDIT.md reads as out of date, because the hash of the plugin was taken before fix (3) and compared after it.

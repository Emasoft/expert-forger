---
trdd-id: 4KQ8PTIP
title: Publish the plugin in the marketplace of the user
column: complete
status: archived
created: 2026-12-25T13:54:53+0100
updated: 2027-01-01T13:34:25+0100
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
unblock-when: [decision:user-adds-the-git-remote]
pre-block-column: dev
review-after: 2026-12-28
blocked-by: []
implementation-commits: [b7c07f1, 942ba4b, a6709bb, 9b0212b, b8fac49]
---

# Publish the plugin in the marketplace of the user

## Problem
USER, 2026-12-25 (verbatim): "why are you so slow? parallelize and fan out subagents with workflows. but complete this plugin and publish it!!!!"
The plugin has no remote. The other plugins of the user are public repositories Emasoft/<name>, listed in Emasoft/emasoft-plugins.

## Design
This order lifts the standing rule "never push" for this release. The open cards are fixed in eight parallel worktrees, reviewed and merged. Then: all tests, the strict check, the CPV validation, a search of the history for secrets and private data, a changelog, a workflow that runs the tests on Linux, macOS and Windows. Then the repository Emasoft/expert-forger is made public, a release is tagged, and an entry goes into Emasoft/emasoft-plugins. Last, the plugin is installed from the marketplace into an empty home folder and tried.
What a public reader must know stands in the README: what was tried, what was not, and what costs money.

## Acceptance
- [x] Every open card is done, or named in the README or on the board as open
- [x] All tests, the strict check and the official validator pass on the commit that is published
- [x] No secret, address, user name or path of this machine is in the published files or their history
- [x] The tests pass on GitHub on Linux, macOS and Windows, or the README says where they do not
- [x] The plugin can be installed from the marketplace into an empty home folder, and its commands run there

## Approval log

- 2026-12-25T13:54:53+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-25T15:50:13+0100 — column → dev by main-agent@expert-forger.
- 2026-12-26T19:03:47+0100 — column → blocked by main-agent@expert-forger. the user adds the git remote, the harness leaves that to the person
- 2027-01-01T12:48:56+0100 — column → dev by main-agent@expert-forger.
- 2027-01-01T13:34:25+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column dev).

## Notes

The history of main was searched on 2026-12-25 in every added line for names of the user, any address, home folders, disks and the name of the machine: one real trace, the name of a disk in an old version of card A00W74ZD. The third criterion asks for none in the history. The user was asked whether the full history or a fresh one is published; the main agent recommends the full one.
The fixes run as a workflow with up to 24 agents (eight workers, eight reviewers, up to eight repairs; Opus for the worker and the repair of the guard, Sonnet for the rest). No cost was measured before the start. After 100 minutes the workers had used 13.3 million tokens, counting what is read from the cache as a tenth.
The marketplace validator (CPV) on eb84e59: 6 critical and 22 major findings, each looked at with its line. Critical: four cards that quote attack texts, the text of a refusal in the guard, an example command in the hook guide. Major, 20 of no defect: four cards that quote attacks, two cards and two tests with example commands or paths, four lines of the gate and the chunker that name invisible signs in order to remove them, the file header of old Office files, three lines of the hook tester that set the variables Claude Code sets, three example paths, the placeholder skill-name. Major, 2 real and of style: skills/plugin-structure (5,151 estimated tokens) and skills/skill-development (5,600) are over its limit of 5,000.
Correction, 2026-12-26: the six critical findings are four in three cards, one in the guard and one in the hook guide. The ten findings in cards were each read since: all quote attacks or describe them, none is a defect.
History searched again on 2026-12-26, on a8cf7b9: every added line of main and every commit message, for the login name, the machine, the handle of the account address, disks, home folders and addresses. Found: the name of the disk in an old version of card A00W74ZD, as before; and an address at gmail.com with an Italian mobile number, made up as an example by an auditor, in card HUI5QM7X and in tests/test_read.py. The address may belong to somebody. The test now uses example.org; the archived card and the history still hold it.
Correction: the search noted above as made on a8cf7b9 ran one commit earlier, on c264fbd, left out merges, file names and the real name of the user, and ran no secret scanner. Repeated in full on dd248d6 (376 commits, 60,848 added lines with merges, 559 file names, all messages, authors and tags; login, real name, both names of the machine, the handle of the account address, disks, home folders, phone prefix, network addresses; gitleaks): the same two traces and nothing else, no secret. It must run again on the commit that is published. Besides, design/ quotes orders of the user word for word.
CPV on dd248d6: 6 critical, 23 major. The 28 findings of eb84e59 are the same (cards moved to archived, line numbers changed); the new one is the quoted example path /home/postgres in card 8WI5SLH1, no defect. Still real: the two guides over 5,000 tokens.
On a224810, 2026-12-26: 658 of 658 tests and the strict check pass on macOS with Python 3.15 and 3.9. The history search (390 commits, merges, file names, messages, authors, gitleaks) finds the same two traces and no secret. CPV: 6 critical, 22 major; the size of plugin-structure is no finding any more, and that of skill-development was corrected right after it (d8acfcd), so none of the known findings is a defect. Both run again on the commit that is published.
On b914161: 659 of 659 tests and the strict check pass with Python 3.15 and 3.9; CPV gives 6 critical and 20 major findings, none about the size of a guide any more.
USER, 2026-12-26, asked in a dialog whether the full git history may become public, with the disk name, the invented address with its phone number and the orders word for word named in the question, chose: "Yes, full history (Recommended)". The CPV findings were told to the user in the session, not in that question. Still needed: the user adds the remote, because the harness leaves that to the person.
On 62b74c5, 2026-12-26: 661 of 661 tests and the strict check pass with Python 3.15 and 3.9; CPV gives the same 6 critical and 20 major findings as on b914161; the history search (403 commits) finds the same two traces and no secret. The nine old worktrees were compared with main, uncommitted files included: every function and test in them was in main at some time, the eight missing today are old names of the guard that its rewrite removed. 13 lines never were in main in that form; main holds rewritten forms of the parts looked up. All of this runs again on the commit that is published.
Correction, 2026-12-26: eleven names of the old worktrees are missing in main today, not eight. The other three, from the worktree next, were replaced on purpose: edited and newest compared file times and gave way to comparing contents (ad8ad43), proof was rewritten when the version of a statement stopped proving numbers (eba5849). The comparison shows that the work reached main, not that each line is still there. On f833f44: 661 of 661 tests with both Pythons, the strict check, CPV 6 critical and 20 major, the history search with the same two traces and no secret.
2026-12-27, CPV 5.39.8 on 04c2609: 6 critical, 21 major. One was real (order of imports, fixed in fd0c093). The other 26 were opened one by one: all false alarms. Patterns of our own gate and signature checks (gate.py, ingest.py, convert.py), a refusal text of the guard, defaults of a test script (test-hook.sh sets a variable only when it is empty), attacks as inputs of tests/test_guard.py, example paths in the bundled guides, and cards that quote attacks and paths.
USER, 2027-01-01, answers in a dialog (the question named the remote, the private push, the tests on three systems, the change to public, tag 0.5.0 and the entry in emasoft-plugins): publishing "Yes, publish it all (Recommended)"; the disk name in the history "Leave it in (Recommended)"; a forge of a whole book "No, publish without it (Recommended)".
2027-01-01, published from b8fac49. Checks on it: 778 of 778 tests with Python 3.15.3 and 3.9.6, the strict check and the official validator of Claude Code 2.1.358. CPV 5.39.8: the same 6 critical and 20 major findings as on a9e7114, each opened there, all false alarms. History search (459 commits, messages, file names, tags, gitleaks): no secret; only the two traces that the user was told of, and accepted (the disk name) or saw named in the question (the invented address).
GitHub run 53138336685 on b8fac49: ubuntu 3.9 and 3.14, macOS 3.9 and 3.14, Windows 3.14 pass. Skipped: 17 of 778 on Linux, 16 on macOS, 45 on Windows; the README and the changelog say which. Nobody has used the plugin on Linux or Windows.
What the runs on Windows and Linux found was more than test wording: a quoted backslash path of a corpus script passed the guard, the audit kept folders of the machine, text was written in the letters of the console, and without pdfimages a PDF with text could be refused as a scan (b7c07f1, a6709bb, 9b0212b).
Repository public, tag and release v0.5.0 on b8fac49, entry merged as pull request 12 of Emasoft/emasoft-plugins (f29e3ee). Installed from there into an empty home folder on macOS: version 0.5.0, files equal to the repository; init, add, ingest, outline, sources, changed, status, scan and validate ran, and the guard refused a corpus script. No slash command and no paid practice case ran on this build.

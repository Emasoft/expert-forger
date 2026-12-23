---
description: Show the progress of a forge run and the next step
argument-hint: "[workspace]"
allowed-tools: Bash(expert-forge status), Bash(expert-forge -w *)
---

Workspace argument (may be empty): $ARGUMENTS

Run `expert-forge status`, or `expert-forge -w <workspace> status` if a workspace was given. Report the finished stages, the loop counts and the NEXT line in at most three lines.

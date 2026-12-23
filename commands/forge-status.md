---
description: Show the progress of a forge run and the next step
argument-hint: "[workspace]"
allowed-tools: Bash("${CLAUDE_PLUGIN_ROOT}/scripts/expert-forge" *)
---

Workspace argument (may be empty): $ARGUMENTS

Run `"${CLAUDE_PLUGIN_ROOT}/scripts/expert-forge" status`, with `-w <workspace>` before `status` if a workspace was given. Report the finished stages, the loop counts and the NEXT line in at most three lines.

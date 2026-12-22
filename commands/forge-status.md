---
description: Show forge workspace stage status and the next stage to run
argument-hint: [workspace-dir]
allowed-tools: ["Bash"]
---

Run `python3 ${CLAUDE_PLUGIN_ROOT}/skills/forge-router/scripts/forge_status.py --workspace $1` (use `./forge` if $1 is empty) and report the completed stages, loop counts and the NEXT stage in three lines.

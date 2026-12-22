---
description: Validate a plugin against plugin-dev checklists, grade the rubric and write AUDIT.md
argument-hint: <plugin-root>
allowed-tools: ["Bash", "Read", "Write", "Edit", "Grep", "Glob"]
---

Use the forge-audit skill on the plugin at $1: fetch or reuse plugin-dev, run `validate_plugin.py --strict`, plugin-dev's `validate-agent.sh` on each agent, the secrets scan and `run_scanners.py`, fix every issue (maximum 3 loops), run `grade_rubric.py` (or the forge-grader agent), then write $1/AUDIT.md from the template with every exit code.

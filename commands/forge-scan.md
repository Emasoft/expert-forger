---
description: Check any plugin folder for loading defects, secrets and unsafe content
argument-hint: "<plugin folder>"
allowed-tools: Bash("${CLAUDE_PLUGIN_ROOT}/scripts/expert-forge" validate *)
---

Run `"${CLAUDE_PLUGIN_ROOT}/scripts/expert-forge" validate "$0" --strict` and explain each error and warning with its fix. If `skill-scanner` is installed, also run `skill-scanner scan-all "$0/skills" --fail-on-severity high`. Name tools that were not available. Change nothing.

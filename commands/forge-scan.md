---
description: Run the forge security gate (sanitizer, secrets scan, skill scanners) on a path
argument-hint: <path>
allowed-tools: ["Bash", "Read"]
---

Use the forge-security-gate skill to scan $1:

1. `python3 ${CLAUDE_PLUGIN_ROOT}/skills/forge-security-gate/scripts/sanitize.py --in $1 --out ./forge/work/scan-clean --quarantine ./forge/quarantine --report-only`
2. `python3 ${CLAUDE_PLUGIN_ROOT}/skills/forge-security-gate/scripts/secrets_scan.py $1`
3. `python3 ${CLAUDE_PLUGIN_ROOT}/skills/forge-security-gate/scripts/run_scanners.py $1 --tsv ./forge/work/security.tsv`

Report every exit code, triage flagged lines (ranged reads only), and list UNAVAILABLE scanners explicitly.

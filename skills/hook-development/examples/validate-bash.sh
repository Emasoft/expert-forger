#!/bin/bash
# Example PreToolUse hook for validating Bash commands
# This script demonstrates bash command validation patterns

set -euo pipefail

# Read input from stdin
input=$(cat)

# Extract command
command=$(echo "$input" | jq -r '.tool_input.command // empty')

# Validate command exists
if [ -z "$command" ]; then
  echo '{"continue": true}' # No command to validate
  exit 0
fi

# No quick approval by the first word: "ls; <anything>" would pass unread
# Check for destructive operations
if [[ "$command" == *"rm -rf"* ]] || [[ "$command" == *"rm -fr"* ]]; then
  echo "Dangerous command detected: rm -rf" >&2
  exit 2
fi

# Check for other dangerous commands. "> /dev/null" and its like are everyday redirects, so they are taken out first.
# Only where the name ends there: /dev/ttyUSB0 is a serial line and /dev/null/../sda is a disk
rest=$(printf '%s\n' "$command" | sed -E 's#> /dev/(null|stdout|stderr|tty)($|[[:space:];&|()<>])#\2#g')
if [[ "$command" == *"dd if="* ]] || [[ "$command" == *"mkfs"* ]] || [[ "$rest" == *"> /dev/"* ]]; then
  echo "Dangerous system operation detected" >&2
  exit 2
fi

# Check for privilege escalation: "ask" is read from JSON on stdout with exit 0
if [[ "$command" == sudo* ]] || [[ "$command" =~ ^su($|[^[:alnum:]_-]) ]]; then
  echo '{"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "ask", "permissionDecisionReason": "Command requires elevated privileges"}}'
  exit 0
fi

# No objection: the normal permission flow applies
exit 0

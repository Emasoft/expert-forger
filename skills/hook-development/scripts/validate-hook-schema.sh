#!/bin/bash
# Hook Schema Validator
# Validates hooks.json structure and checks for common issues

set -euo pipefail

# Usage
if [ $# -eq 0 ]; then
  echo "Usage: $0 <path/to/hooks.json>"
  echo ""
  echo "Validates hook configuration file for:"
  echo "  - Valid JSON syntax"
  echo "  - Required fields"
  echo "  - Hook type validity"
  echo "  - Matcher patterns"
  echo "  - Timeout ranges"
  exit 1
fi

HOOKS_FILE="$1"

if [ ! -f "$HOOKS_FILE" ]; then
  echo "❌ Error: File not found: $HOOKS_FILE"
  exit 1
fi

echo "🔍 Validating hooks configuration: $HOOKS_FILE"
echo ""

# Check 1: Valid JSON
echo "Checking JSON syntax..."
if ! jq empty "$HOOKS_FILE" 2>/dev/null; then
  echo "❌ Invalid JSON syntax"
  exit 1
fi
echo "✅ Valid JSON"

# Check 2: Root structure
echo ""
echo "Checking root structure..."
VALID_EVENTS=("SessionStart" "Setup" "UserPromptSubmit" "UserPromptExpansion" "PreToolUse" "PermissionRequest" "PermissionDenied" "PostToolUse" "PostToolUseFailure" "PostToolBatch" "Notification" "MessageDisplay" "SubagentStart" "SubagentStop" "TaskCreated" "TaskCompleted" "Stop" "StopFailure" "TeammateIdle" "InstructionsLoaded" "ConfigChange" "CwdChanged" "DirectoryAdded" "FileChanged" "WorktreeCreate" "WorktreeRemove" "PreCompact" "PostCompact" "PreModelSwitch" "PostModelSwitch" "Elicitation" "ElicitationResult" "SessionEnd")

# Events that accept prompt hooks; all but PermissionRequest also accept agent hooks
PROMPT_EVENTS=" PermissionDenied PermissionRequest PostToolBatch PostToolUse PostToolUseFailure PreToolUse Stop SubagentStop TaskCompleted TaskCreated TeammateIdle UserPromptExpansion UserPromptSubmit "

# Plugin hooks files wrap the event map in a "hooks" key
if jq -e 'type == "object" and has("hooks")' "$HOOKS_FILE" >/dev/null; then
  ROOT=".hooks"
else
  ROOT=""
  echo "⚠️  No top-level \"hooks\" key: plugin hooks files need this wrapper"
fi

events=$(jq -r "${ROOT:-.} | keys[]" "$HOOKS_FILE")

for event in $events; do
  found=false
  for valid_event in "${VALID_EVENTS[@]}"; do
    if [ "$event" = "$valid_event" ]; then
      found=true
      break
    fi
  done

  if [ "$found" = false ]; then
    echo "⚠️  Unknown event type: $event"
  fi
done
echo "✅ Root structure valid"

# Check 3: Validate each hook
echo ""
echo "Validating individual hooks..."

error_count=0
warning_count=0

for event in $events; do
  hook_count=$(jq -r "$ROOT.\"$event\" | length" "$HOOKS_FILE")

  for ((i=0; i<hook_count; i++)); do
    # Check hooks array exists (matcher is optional)
    hooks=$(jq -r "$ROOT.\"$event\"[$i].hooks // empty" "$HOOKS_FILE")
    if [ -z "$hooks" ] || [ "$hooks" = "null" ]; then
      echo "❌ ${event}[$i]: Missing 'hooks' array"
      error_count=$((error_count+1))
      continue
    fi

    # Validate each hook in the array
    hook_array_count=$(jq -r "$ROOT.\"$event\"[$i].hooks | length" "$HOOKS_FILE")

    for ((j=0; j<hook_array_count; j++)); do
      hook="$ROOT.\"$event\"[$i].hooks[$j]"
      hook_type=$(jq -r "$hook.type // empty" "$HOOKS_FILE")

      if [ -z "$hook_type" ]; then
        echo "❌ ${event}[$i].hooks[$j]: Missing 'type' field"
        error_count=$((error_count+1))
        continue
      fi

      # Check type-specific fields
      case "$hook_type" in
        command) required="command" ;;
        http) required="url" ;;
        mcp_tool) required="server tool" ;;
        prompt|agent) required="prompt" ;;
        *)
          echo "❌ ${event}[$i].hooks[$j]: Invalid type '$hook_type' (must be command, http, mcp_tool, prompt or agent)"
          error_count=$((error_count+1))
          continue
          ;;
      esac

      for field in $required; do
        value=$(jq -r "$hook.$field // empty" "$HOOKS_FILE")
        if [ -z "$value" ]; then
          echo "❌ ${event}[$i].hooks[$j]: $hook_type hooks must have '$field' field"
          error_count=$((error_count+1))
        elif [ "$field" = "command" ]; then
          # Check for hardcoded paths
          if [[ "$value" == /* ]] && [[ "$value" != *'${CLAUDE_PLUGIN_ROOT}'* ]]; then
            echo "⚠️  ${event}[$i].hooks[$j]: Hardcoded absolute path detected. Consider using \${CLAUDE_PLUGIN_ROOT}"
            warning_count=$((warning_count+1))
          fi
        fi
      done

      # Check the event supports this hook type
      supported=true
      case "$hook_type" in
        prompt) [[ "$PROMPT_EVENTS" == *" $event "* ]] || supported=false ;;
        agent) [[ "$PROMPT_EVENTS" == *" $event "* && "$event" != "PermissionRequest" ]] || supported=false ;;
        http) [[ "$event" != "SessionStart" && "$event" != "Setup" ]] || supported=false ;;
      esac
      if [ "$supported" = false ]; then
        echo "⚠️  ${event}[$i].hooks[$j]: $hook_type hooks are not supported on $event"
        warning_count=$((warning_count+1))
      fi

      # Check timeout
      timeout=$(jq -r "$hook.timeout // empty" "$HOOKS_FILE")
      if [ -n "$timeout" ] && [ "$timeout" != "null" ]; then
        if ! [[ "$timeout" =~ ^[0-9]+$ ]]; then
          echo "❌ ${event}[$i].hooks[$j]: Timeout must be a number"
          error_count=$((error_count+1))
        elif [ "$timeout" -gt 600 ]; then
          echo "⚠️  ${event}[$i].hooks[$j]: Timeout $timeout seconds is very high (default is 600s or less)"
          warning_count=$((warning_count+1))
        elif [ "$timeout" -lt 5 ]; then
          echo "⚠️  ${event}[$i].hooks[$j]: Timeout $timeout seconds is very low"
          warning_count=$((warning_count+1))
        fi
      fi
    done
  done
done

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
if [ $error_count -eq 0 ] && [ $warning_count -eq 0 ]; then
  echo "✅ All checks passed!"
  exit 0
elif [ $error_count -eq 0 ]; then
  echo "⚠️  Validation passed with $warning_count warning(s)"
  exit 0
else
  echo "❌ Validation failed with $error_count error(s) and $warning_count warning(s)"
  exit 1
fi

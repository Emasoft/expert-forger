# Advanced Hook Use Cases

This reference covers advanced hook patterns and techniques for sophisticated automation workflows.

JSON snippets that start at an event name show the event map only: in a hooks or settings file, put it under a top-level `"hooks"` key.

Sections: Multi-Stage Validation, Conditional Hook Execution, Hook Chaining via State, Dynamic Hook Configuration, Context-Aware Agent Hooks, Performance Optimization, Cross-Event Workflows, Integration with External Systems, Security Patterns, Testing Advanced Hooks, Best Practices, Common Pitfalls.

## Multi-Stage Validation

Combine command and prompt hooks for layered validation:

```json
{
  "PreToolUse": [
    {
      "matcher": "Bash",
      "hooks": [
        {
          "type": "command",
          "command": "bash \"${CLAUDE_PLUGIN_ROOT}\"/scripts/quick-check.sh",
          "timeout": 5
        },
        {
          "type": "prompt",
          "prompt": "Deep analysis of bash command: $ARGUMENTS",
          "timeout": 15,
          "continueOnBlock": true
        }
      ]
    }
  ]
}
```

**Use case:** A deterministic block for the obvious cases, beside a judgment of everything

**Example quick-check.sh:**
```bash
#!/bin/bash
input=$(cat)
command=$(echo "$input" | jq -r '.tool_input.command')

# Block what needs no judgment
if [[ "$command" == *"rm -rf"* ]]; then
  echo "Blocked: rm -rf" >&2
  exit 2
fi

# No objection
exit 0
```

Both hooks run at the same time, so the command hook cannot spare the prompt hook a call. Each can block on its own.

## Conditional Hook Execution

Execute hooks based on environment or context:

```bash
#!/bin/bash
# Only run in CI environment
if [ -z "$CI" ]; then
  echo '{"continue": true}' # Skip in non-CI
  exit 0
fi

# Run validation logic in CI
input=$(cat)
# ... validation code ...
```

**Use cases:**
- Different behavior in CI vs local development
- Project-specific validation
- User-specific rules

**Example: Skip certain checks for trusted users:**
```bash
#!/bin/bash
# Skip detailed checks for admin users
if [ "$USER" = "admin" ]; then
  exit 0
fi

# Full validation for other users
input=$(cat)
# ... validation code ...
```

## Hook Chaining via State

Share state between hooks using temporary files keyed on `session_id` (each hook run is a new process):

```bash
# Hook 1: Analyze and save state
#!/bin/bash
input=$(cat)
session_id=$(echo "$input" | jq -r '.session_id')
command=$(echo "$input" | jq -r '.tool_input.command')

# Analyze command
risk_level=$(calculate_risk "$command")
echo "$risk_level" > "/tmp/hook-state-$session_id"

exit 0
```

```bash
# Hook 2: Use saved state
#!/bin/bash
session_id=$(cat | jq -r '.session_id')
risk_level=$(cat "/tmp/hook-state-$session_id" 2>/dev/null || echo "unknown")

if [ "$risk_level" = "high" ]; then
  echo "High risk operation detected" >&2
  exit 2
fi
```

**Important:** This only works for sequential hook events (e.g., PreToolUse then PostToolUse), not parallel hooks.

## Dynamic Hook Configuration

Modify hook behavior based on project configuration:

```bash
#!/bin/bash
cd "$CLAUDE_PROJECT_DIR" || exit 1

# Read project-specific config
if [ -f ".claude-hooks-config.json" ]; then
  strict_mode=$(jq -r '.strict_mode' .claude-hooks-config.json)

  if [ "$strict_mode" = "true" ]; then
    :  # apply strict validation here
  else
    :  # apply lenient validation here
  fi
fi
```

**Example .claude-hooks-config.json:**
```json
{
  "strict_mode": true,
  "allowed_commands": ["ls", "pwd", "grep"],
  "forbidden_paths": ["/etc", "/sys"]
}
```

## Context-Aware Agent Hooks

Use transcript and session context for intelligent decisions. A prompt hook is a single model call with no tools, so use an `agent` hook when files must be read:

```json
{
  "Stop": [
    {
      "matcher": "*",
      "hooks": [
        {
          "type": "agent",
          "prompt": "Review the full transcript at transcript_path. Check: 1) Were tests run after code changes? 2) Did the build succeed? 3) Were all user questions answered? 4) Is there any unfinished work? Respond ok: true only if everything is complete. $ARGUMENTS"
        }
      ]
    }
  ]
}
```

The agent can read the transcript file and make context-aware decisions.

## Performance Optimization

### Caching Validation Results

Cache by everything that decides the result: the tool, its whole input, and the check itself. A cache by file path alone lets any later content for that path through, and one without the check keeps old approvals after the check became stricter. On success print no decision: `"allow"` skips the permission prompt, while silence leaves the user's own rules in force.

```bash
#!/bin/bash
set -o pipefail
input=$(cat)
checked="${CLAUDE_PLUGIN_DATA:?}/checked"
check="$(dirname "$0")/validate.sh"

# Without a key nothing may pass as checked
key=$({ jq -ceS 'select(.tool_input) | [.tool_name, .tool_input]' <<< "$input" && cat "$check"; } | openssl dgst -sha256 -r | cut -d' ' -f1) || {
  echo "Cannot read the hook input" >&2
  exit 2
}
[ -e "$checked/$key" ] && exit 0  # the same input passed before

if ! bash "$check" <<< "$input" >&2; then
  exit 2
fi
mkdir -p "$checked" && : > "$checked/$key"
```

### Parallel Execution Optimization

Since hooks run in parallel, design them to be independent:

```json
{
  "PreToolUse": [
    {
      "matcher": "Write",
      "hooks": [
        {
          "type": "command",
          "command": "bash check-size.sh",
          "timeout": 2
        },
        {
          "type": "command",
          "command": "bash check-path.sh",
          "timeout": 2
        },
        {
          "type": "prompt",
          "prompt": "Check content safety",
          "timeout": 10,
          "continueOnBlock": true
        }
      ]
    }
  ]
}
```

All three hooks run simultaneously, and none needs the result of another.

## Cross-Event Workflows

Coordinate hooks across different events. Each hook run is a new process, so key shared files on the `session_id` from the hook input:

**SessionStart - Set up tracking:**
```bash
#!/bin/bash
# Initialize session tracking
session_id=$(cat | jq -r '.session_id')
echo "0" > "/tmp/test-count-$session_id"
echo "0" > "/tmp/build-count-$session_id"
```

**PostToolUse - Track events:**
```bash
#!/bin/bash
input=$(cat)
session_id=$(echo "$input" | jq -r '.session_id')
tool_name=$(echo "$input" | jq -r '.tool_name')

if [ "$tool_name" = "Bash" ]; then
  command=$(echo "$input" | jq -r '.tool_input.command')
  if [[ "$command" == *"test"* ]]; then
    count=$(cat "/tmp/test-count-$session_id" 2>/dev/null || echo "0")
    echo $((count + 1)) > "/tmp/test-count-$session_id"
  fi
fi
```

**Stop - Verify based on tracking:**
```bash
#!/bin/bash
input=$(cat)
# Claude is already continuing because of a Stop hook: blocking again would loop
if [ "$(echo "$input" | jq -r '.stop_hook_active')" = "true" ]; then
  exit 0
fi
session_id=$(echo "$input" | jq -r '.session_id')
test_count=$(cat "/tmp/test-count-$session_id" 2>/dev/null || echo "0")

if [ "$test_count" -eq 0 ]; then
  echo "No tests were run" >&2
  exit 2
fi
```

## Integration with External Systems

### Slack Notifications

```bash
#!/bin/bash
input=$(cat)
tool_name=$(echo "$input" | jq -r '.tool_name')
decision="blocked"

# Send notification to Slack
curl -X POST "$SLACK_WEBHOOK" \
  -H 'Content-Type: application/json' \
  -d "{\"text\": \"Hook ${decision} ${tool_name} operation\"}" \
  2>/dev/null

echo "Hook ${decision} ${tool_name} operation" >&2
exit 2
```

### Database Logging

```bash
#!/bin/bash
input=$(cat)

# :'data' is quoted by psql. Never paste hook input into the SQL text: a quote in it would end the string.
psql "$DATABASE_URL" -v data="$input" > /dev/null 2>&1 <<'SQL'
INSERT INTO hook_logs (event, data) VALUES ('PreToolUse', :'data');
SQL

exit 0
```

psql fills in `:'data'` only in SQL that it reads from a file or from standard input, not in `-c`. The input can hold secrets: log only the fields you need.

### Metrics Collection

```bash
#!/bin/bash
input=$(cat)
tool_name=$(echo "$input" | jq -r '.tool_name')

# Send metrics to monitoring system
echo "hook.pretooluse.${tool_name}:1|c" | nc -u -w1 statsd.local 8125

exit 0
```

## Security Patterns

### Rate Limiting

```bash
#!/bin/bash
input=$(cat)
command=$(echo "$input" | jq -r '.tool_input.command')

# Track command frequency
rate_file="/tmp/hook-rate-$(echo "$input" | jq -r '.session_id')"
current_minute=$(date +%Y%m%d%H%M)

if [ -f "$rate_file" ]; then
  last_minute=$(head -1 "$rate_file")
  count=$(tail -1 "$rate_file")

  if [ "$current_minute" = "$last_minute" ]; then
    if [ "$count" -gt 10 ]; then
      echo "Rate limit exceeded" >&2
      exit 2
    fi
    count=$((count + 1))
  else
    count=1
  fi
else
  count=1
fi

echo "$current_minute" > "$rate_file"
echo "$count" >> "$rate_file"

exit 0
```

### Audit Logging

```bash
#!/bin/bash
input=$(cat)
tool_name=$(echo "$input" | jq -r '.tool_name')
timestamp=$(date -Iseconds)

# Append to audit log
echo "$timestamp | $USER | $tool_name | $input" >> ~/.claude/audit.log

exit 0
```

### Secret Detection

```bash
#!/bin/bash
input=$(cat)
content=$(echo "$input" | jq -r '.tool_input.content')

# Check for common secret patterns
if echo "$content" | grep -qE "(api[_-]?key|password|secret|token).{0,20}['\"]?[A-Za-z0-9]{20,}"; then
  echo "Potential secret detected in content" >&2
  exit 2
fi

exit 0
```

## Testing Advanced Hooks

### Unit Testing Hook Scripts

```bash
# test-hook.sh
#!/bin/bash

# Test 1: Approve safe command
result=$(echo '{"tool_input": {"command": "ls"}}' | bash validate-bash.sh)
if [ $? -eq 0 ]; then
  echo "✓ Test 1 passed"
else
  echo "✗ Test 1 failed"
fi

# Test 2: Block dangerous command
result=$(echo '{"tool_input": {"command": "rm -rf /"}}' | bash validate-bash.sh)
if [ $? -eq 2 ]; then
  echo "✓ Test 2 passed"
else
  echo "✗ Test 2 failed"
fi
```

### Integration Testing

Create test scenarios that exercise the full hook workflow:

```bash
# integration-test.sh
#!/bin/bash

# Set up test environment
export CLAUDE_PROJECT_DIR="/tmp/test-project"
export CLAUDE_PLUGIN_ROOT="$(pwd)"
mkdir -p "$CLAUDE_PROJECT_DIR"

# Test SessionStart hook
echo '{}' | bash hooks/session-start.sh
if [ -f "/tmp/session-initialized" ]; then
  echo "✓ SessionStart hook works"
else
  echo "✗ SessionStart hook failed"
fi

# Clean up
rm -rf "$CLAUDE_PROJECT_DIR"
```

## Best Practices for Advanced Hooks

1. **Keep hooks independent**: Don't rely on execution order
2. **Use timeouts**: Set appropriate limits for each hook type
3. **Handle errors gracefully**: Provide clear error messages
4. **Document complexity**: Explain advanced patterns in README
5. **Test thoroughly**: Cover edge cases and failure modes
6. **Monitor performance**: Track hook execution time
7. **Version configuration**: Use version control for hook configs
8. **Provide escape hatches**: Allow users to bypass hooks when needed

## Common Pitfalls

### ❌ Assuming Hook Order

```bash
# BAD: Assumes hooks run in specific order
# Hook 1 saves state, Hook 2 reads it
# This can fail because hooks run in parallel!
```

### ❌ Long-Running Hooks

```bash
# BAD: Hook takes 2 minutes to run
sleep 120
# This blocks the workflow until it ends or hits the hook timeout
```

### ❌ Uncaught Exceptions

```bash
# BAD: Script crashes on unexpected input
file_path=$(echo "$input" | jq -r '.tool_input.file_path')
cat "$file_path"  # Fails if file doesn't exist
```

### ✅ Proper Error Handling

```bash
# GOOD: Handles errors gracefully
file_path=$(echo "$input" | jq -r '.tool_input.file_path')
if [ ! -f "$file_path" ]; then
  echo '{"continue": true, "systemMessage": "File not found, skipping check"}'
  exit 0
fi
```

## Conclusion

Advanced hook patterns enable sophisticated automation while maintaining reliability and performance. Use these techniques when basic hooks are insufficient, but always prioritize simplicity and maintainability.

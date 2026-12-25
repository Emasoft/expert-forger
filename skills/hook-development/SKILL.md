---
name: hook-development
description: This skill should be used when the user asks to "create a hook", "add a PreToolUse/PostToolUse/Stop hook", "validate tool use", "implement prompt-based hooks", "use ${CLAUDE_PLUGIN_ROOT}", "set up event-driven automation", "block dangerous commands", or mentions hook events (PreToolUse, PostToolUse, Stop, SubagentStop, SessionStart, SessionEnd, UserPromptSubmit, PreCompact, Notification). Provides comprehensive guidance for creating and implementing Claude Code plugin hooks with focus on advanced prompt-based hooks API.
---

# Hook Development for Claude Code Plugins

> **Paths in this guide:** `<PLUGIN_ROOT>`, `<PLUGIN_DATA>` and `<PROJECT_DIR>` stand for variables: write a dollar sign followed by `{CLAUDE_PLUGIN_ROOT}`, `{CLAUDE_PLUGIN_DATA}` or `{CLAUDE_PROJECT_DIR}`. They are not written out here because Claude Code would fill in the folders of this machine when it loads the guide. Files under `references/` and `examples/` show the real form.

## Overview

Hooks are event-driven automation scripts that execute in response to Claude Code events. Use hooks to validate operations, enforce policies, add context, and integrate external tools into workflows.

**Key capabilities:**
- Validate tool calls before execution (PreToolUse)
- React to tool results (PostToolUse)
- Enforce completion standards (Stop, SubagentStop)
- Load project context (SessionStart)
- Automate workflows across the development lifecycle

## Hook Types

### Prompt-Based Hooks (Recommended)

Use LLM-driven decision making for context-aware validation:

```json
{
  "type": "prompt",
  "prompt": "Evaluate if this tool use is appropriate: $ARGUMENTS",
  "timeout": 30
}
```

**Supported events:** PreToolUse, PostToolUse, PostToolUseFailure, PostToolBatch, PermissionRequest, PermissionDenied, UserPromptSubmit, UserPromptExpansion, Stop, SubagentStop, TaskCreated, TaskCompleted, TeammateIdle (on PermissionDenied the output is discarded)

The model answers `{"ok": true}` or `{"ok": false, "reason": "..."}`; `$ARGUMENTS` is replaced by the hook input JSON. On PreToolUse and PostToolUse, `ok: false` ends the turn unless the hook sets `continueOnBlock: true`.

**Benefits:**
- Context-aware decisions based on natural language reasoning
- Flexible evaluation logic without bash scripting
- Better edge case handling
- Easier to maintain and extend

### Command Hooks

Execute bash commands for deterministic checks:

```json
{
  "type": "command",
  "command": "bash \"<PLUGIN_ROOT>\"/scripts/validate.sh",
  "timeout": 60
}
```

**Use for:**
- Fast deterministic validations
- File system operations
- External tool integrations
- Performance-critical checks

### Other Hook Types

- `http`: POST the event JSON to a `url`
- `mcp_tool`: call a `tool` on a configured MCP `server`
- `agent`: a subagent with tools (Read, Grep, Glob) verifies the `prompt` before deciding (experimental)

Command hooks also accept `async: true` (run in the background, cannot block) and, with `http` hooks, `onFailure: "block"`. Tool events accept `if` (one permission rule, such as `"Bash(git *)"`).

- `args`: a list. `command` is then run directly, without a shell, and each element is one argument, so a path with spaces needs no quotes.
- `asyncRewake: true`: runs in the background and wakes Claude when the hook exits 2. `shell`: `"bash"` or `"powershell"` (ignored with `args`).
- `statusMessage`: the spinner text while the hook runs. `once: true` removes a hook after its first successful run, and only counts in skill frontmatter.

## Hook Configuration Formats

### Plugin hooks.json Format

**For plugin hooks** in `hooks/hooks.json`, use wrapper format:

```json
{
  "description": "Brief explanation of hooks (optional)",
  "hooks": {
    "PreToolUse": [...],
    "Stop": [...],
    "SessionStart": [...]
  }
}
```

**Key points:**
- `description` field is optional
- `hooks` field is required wrapper containing actual hook events
- This is the **plugin-specific format**

**Example:**
```json
{
  "description": "Validation hooks for code quality",
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Write",
        "hooks": [
          {
            "type": "command",
            "command": "\"<PLUGIN_ROOT>\"/hooks/validate.sh"
          }
        ]
      }
    ]
  }
}
```

### Settings Format

**For user settings** (user, project or local settings file), put the events under the `hooks` key:

```json
{
  "hooks": {
    "PreToolUse": [...],
    "Stop": [...],
    "SessionStart": [...]
  }
}
```

**Key points:**
- The `hooks` key is required, next to your other settings
- This is the **settings format**

**Important:** The examples below show the event map that goes under the `hooks` key. In plugin hooks files and in settings files alike, wrap them in `{"hooks": {...}}`.

## Hook Events

### PreToolUse

Execute before any tool runs. Use to approve, deny, or modify tool calls.

**Example (prompt-based):**
```json
{
  "PreToolUse": [
    {
      "matcher": "Write|Edit",
      "hooks": [
        {
          "type": "prompt",
          "prompt": "Validate file write safety. Check: system paths, credentials, path traversal, sensitive content. Respond {\"ok\": true} to allow, or {\"ok\": false, \"reason\": \"...\"} to deny. $ARGUMENTS",
          "continueOnBlock": true
        }
      ]
    }
  ]
}
```

**Output for PreToolUse (command hooks):**
```json
{
  "hookSpecificOutput": {
    "hookEventName": "PreToolUse",
    "permissionDecision": "allow|deny|ask|defer",
    "permissionDecisionReason": "Why",
    "updatedInput": {"field": "modified_value"}
  }
}
```

### PostToolUse

Execute after tool completes. Use to react to results, provide feedback, or log.

**Example:**
```json
{
  "PostToolUse": [
    {
      "matcher": "Edit",
      "hooks": [
        {
          "type": "prompt",
          "prompt": "Check this edit result for syntax errors, security vulnerabilities, or breaking changes. $ARGUMENTS",
          "continueOnBlock": true
        }
      ]
    }
  ]
}
```

**Output behavior:**
- Exit 0: plain stdout goes to the debug log
- Exit 2: stderr fed back to Claude (the tool already ran)
- `hookSpecificOutput.additionalContext` is added to Claude's context; `systemMessage` is shown to the user

### Stop

Execute when main agent considers stopping. Use to validate completeness.

**Example:**
```json
{
  "Stop": [
    {
      "matcher": "*",
      "hooks": [
        {
          "type": "prompt",
          "prompt": "Verify task completion: tests run, build succeeded, questions answered. Respond {\"ok\": true} to allow the stop, or {\"ok\": false, \"reason\": \"...\"} to continue. $ARGUMENTS"
        }
      ]
    }
  ]
}
```

**Decision output (command hooks; omit `decision` to allow the stop):**
```json
{
  "decision": "block",
  "reason": "Required when blocking: why Claude should continue",
  "systemMessage": "Warning shown to the user"
}
```

After Stop hooks have continued the turn 8 times in a row without a tool call, Claude Code ends it anyway (`CLAUDE_CODE_STOP_HOOK_BLOCK_CAP` raises the limit). A command hook that blocks should let the stop pass when `stop_hook_active` is true.

### SubagentStop

Execute when subagent considers stopping. Use to ensure subagent completed its task.

Similar to Stop hook, but for subagents.

### UserPromptSubmit

Execute when user submits a prompt. Use to add context, validate, or block prompts.

**Example:**
```json
{
  "UserPromptSubmit": [
    {
      "matcher": "*",
      "hooks": [
        {
          "type": "prompt",
          "prompt": "Block the prompt if it asks to bypass authentication, permissions, or API security. Otherwise allow it. $ARGUMENTS"
        }
      ]
    }
  ]
}
```

### SessionStart

Execute when a Claude Code session begins or resumes. Use to load context and set environment. Only `command` and `mcp_tool` hooks are supported; matcher values are `startup`, `resume`, `clear`, `compact` and `fork`.

**Example:**
```json
{
  "SessionStart": [
    {
      "matcher": "*",
      "hooks": [
        {
          "type": "command",
          "command": "bash \"<PLUGIN_ROOT>\"/scripts/load-context.sh"
        }
      ]
    }
  ]
}
```

**Special capability:** Persist environment variables using `$CLAUDE_ENV_FILE`:
```bash
echo "export PROJECT_TYPE=nodejs" >> "$CLAUDE_ENV_FILE"
```

See `examples/load-context.sh` for complete example.

### SessionEnd

Execute when session ends. Use for cleanup, logging, and state preservation.

### PreCompact

Execute before context compaction. Use to react to it or block it. To re-add context after compaction, use a SessionStart hook with matcher `compact`.

### Notification

Execute when Claude sends notifications. Use to react to user notifications.

## Hook Output Format

### Standard Output (All Hooks)

```json
{
  "continue": true,
  "suppressOutput": false,
  "systemMessage": "Warning shown to the user"
}
```

- `continue`: If false, halt processing (default true)
- `suppressOutput`: Accepted but has no effect
- `systemMessage`: Warning message shown to the user (to give Claude context, use `hookSpecificOutput.additionalContext`)

### Exit Codes

- `0` - Success. A JSON object on stdout is applied; plain stdout goes to the debug log, except on UserPromptSubmit, UserPromptExpansion, SessionStart and PostModelSwitch, where it is added to Claude's context
- `2` - Blocking error on events that can block (the stderr text is the reason)
- Other - Non-blocking error, the action goes ahead

## Hook Input Format

All hooks receive JSON via stdin with common fields:

```json
{
  "session_id": "abc123",
  "transcript_path": "/path/to/transcript.txt",
  "cwd": "/current/working/dir",
  "permission_mode": "default",
  "hook_event_name": "PreToolUse"
}
```

**Event-specific fields:**

- **PreToolUse:** `tool_name`, `tool_input`, `tool_use_id`
- **PostToolUse:** `tool_name`, `tool_input`, `tool_response`, `tool_use_id`
- **UserPromptSubmit:** `prompt`
- **Stop/SubagentStop:** `stop_hook_active`, `last_assistant_message`

Prompt and agent hooks receive this JSON through the `$ARGUMENTS` placeholder.

## Environment Variables

Available in all command hooks:

- `$CLAUDE_PROJECT_DIR` - Project root path
- `$CLAUDE_PLUGIN_ROOT` - Plugin directory (use for portable paths)
- `$CLAUDE_PLUGIN_DATA` - Plugin data directory that survives plugin updates
- `$CLAUDE_ENV_FILE` - SessionStart, Setup, CwdChanged and FileChanged only: persist env vars here
- `$CLAUDE_CODE_REMOTE` - `"true"` in remote web environments

**Always use <PLUGIN_ROOT> in hook commands for portability:**

```json
{
  "type": "command",
  "command": "bash \"<PLUGIN_ROOT>\"/scripts/validate.sh"
}
```

## Plugin Hook Configuration

In plugins, define hooks in `hooks/hooks.json`:

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Write|Edit",
        "hooks": [
          {
            "type": "prompt",
            "prompt": "Validate file write safety. $ARGUMENTS",
            "continueOnBlock": true
          }
        ]
      }
    ],
    "Stop": [
      {
        "matcher": "*",
        "hooks": [
          {
            "type": "prompt",
            "prompt": "Verify task completion. $ARGUMENTS"
          }
        ]
      }
    ],
    "SessionStart": [
      {
        "matcher": "*",
        "hooks": [
          {
            "type": "command",
            "command": "bash \"<PLUGIN_ROOT>\"/scripts/load-context.sh",
            "timeout": 10
          }
        ]
      }
    ]
  }
}
```

Plugin hooks merge with user's hooks and run in parallel.

## Matchers

### Tool Name Matching

**Exact match:**
```json
"matcher": "Write"
```

**Multiple tools:**
```json
"matcher": "Read|Write|Edit"
```

**Wildcard (all tools):**
```json
"matcher": "*"
```

**Regex patterns:**
```json
"matcher": "mcp__.*__delete.*"  // All MCP delete tools
```

**Note:** Matchers are case-sensitive. A matcher with only letters, digits, `_`, `-`, spaces, `,` and `|` is an exact name or list of names; any other character makes it an unanchored JavaScript regex. Some events (Stop, UserPromptSubmit and others) have no matcher support and ignore it.

### Common Patterns

```json
// All MCP tools
"matcher": "mcp__.*"

// Specific plugin's MCP tools
"matcher": "mcp__plugin_asana_.*"

// All file operations
"matcher": "Read|Write|Edit"

// Bash commands only
"matcher": "Bash"
```

## Security Best Practices

### Input Validation

Always validate inputs in command hooks:

```bash
#!/bin/bash
set -euo pipefail

input=$(cat)
tool_name=$(echo "$input" | jq -r '.tool_name')

# Validate tool name format
if [[ ! "$tool_name" =~ ^[a-zA-Z0-9_-]+$ ]]; then
  echo "Invalid tool name" >&2
  exit 2
fi
```

### Path Safety

Check for path traversal and sensitive files:

```bash
file_path=$(echo "$input" | jq -r '.tool_input.file_path')

# Deny path traversal
if [[ "$file_path" == *".."* ]]; then
  echo "Path traversal detected" >&2
  exit 2
fi

# Deny sensitive files
if [[ "$file_path" == *".env"* ]]; then
  echo "Sensitive file" >&2
  exit 2
fi
```

See `examples/validate-write.sh` and `examples/validate-bash.sh` for complete examples.

### Quote All Variables

```bash
# GOOD: Quoted
echo "$file_path"
cd "$CLAUDE_PROJECT_DIR"

# BAD: Unquoted (injection risk)
echo $file_path
cd $CLAUDE_PROJECT_DIR
```

### Set Appropriate Timeouts

```json
{
  "type": "command",
  "command": "bash script.sh",
  "timeout": 10
}
```

**Defaults:** `command`, `http` and `mcp_tool` hooks (600s; 30s on UserPromptSubmit, PreModelSwitch and PostModelSwitch; 10s on MessageDisplay), `prompt` hooks (30s), `agent` hooks (60s). SessionEnd hooks share a 1.5s budget.

## Performance Considerations

### Parallel Execution

All matching hooks run **in parallel**, here all three:

```json
{
  "PreToolUse": [
    {
      "matcher": "Write",
      "hooks": [
        {"type": "command", "command": "check1.sh"},
        {"type": "command", "command": "check2.sh"},
        {"type": "prompt", "prompt": "Validate...", "continueOnBlock": true}
      ]
    }
  ]
}
```

**Design implications:**
- Hooks don't see each other's output
- Non-deterministic ordering
- Design for independence

### Optimization

1. Use command hooks for quick deterministic checks
2. Use prompt hooks for complex reasoning
3. Cache validation results in temp files
4. Minimize I/O in hot paths

## Temporarily Active Hooks

Create hooks that activate conditionally by checking for a flag file or configuration:

**Pattern: Flag file activation**
```bash
#!/bin/bash
# Only active when flag file exists
FLAG_FILE="$CLAUDE_PROJECT_DIR/.enable-strict-validation"

if [ ! -f "$FLAG_FILE" ]; then
  # Flag not present, skip validation
  exit 0
fi

# Flag present, run validation
input=$(cat)
# ... validation logic ...
```

**Pattern: Configuration-based activation**
```bash
#!/bin/bash
# Check configuration for activation
CONFIG_FILE="$CLAUDE_PROJECT_DIR/.claude/plugin-config.json"

if [ -f "$CONFIG_FILE" ]; then
  enabled=$(jq -r '.strictMode // false' "$CONFIG_FILE")
  if [ "$enabled" != "true" ]; then
    exit 0  # Not enabled, skip
  fi
fi

# Enabled, run hook logic
input=$(cat)
# ... hook logic ...
```

**Use cases:**
- Enable strict validation only when needed
- Temporary debugging hooks
- Project-specific hook behavior
- Feature flags for hooks

**Best practice:** Document activation mechanism in plugin README so users know how to enable/disable temporary hooks.

## Hook Lifecycle and Limitations

### When Hook Changes Take Effect

**Important:** Edits to hooks in settings files are normally picked up automatically by the file watcher. Plugin hook changes need `/reload-plugins` or a new session.

**To test hook changes:**
1. Edit hook configuration or scripts
2. For plugin hooks, run `/reload-plugins`
3. Check the loaded hooks with `/hooks`
4. Test hooks with `claude --debug`

### Hook Validation at Startup

Hooks are validated when Claude Code starts:
- Invalid JSON in hooks.json causes loading failure
- A missing script is a non-blocking hook error when the hook fires
- Syntax errors reported in debug mode

Use `/hooks` command to review loaded hooks in current session.

## Debugging Hooks

### Enable Debug Mode

```bash
claude --debug
```

Look for hook registration, execution logs, input/output JSON, and timing information. The log is written to `~/.claude/debug/<session-id>.txt`, not printed to the terminal.

### Test Hook Scripts

Test command hooks directly:

```bash
echo '{"tool_name": "Write", "tool_input": {"file_path": "/test"}}' | \
  bash "<PLUGIN_ROOT>"/scripts/validate.sh

echo "Exit code: $?"
```

### Validate JSON Output

Ensure hooks output valid JSON:

```bash
output=$(./your-hook.sh < test-input.json)
echo "$output" | jq .
```

## Quick Reference

### Hook Events Summary

| Event | When | Use For |
|-------|------|---------|
| PreToolUse | Before tool | Validation, modification |
| PostToolUse | After tool | Feedback, logging |
| UserPromptSubmit | User input | Context, validation |
| Stop | Agent stopping | Completeness check |
| SubagentStop | Subagent done | Task validation |
| SessionStart | Session begins | Context loading |
| SessionEnd | Session ends | Cleanup, logging |
| PreCompact | Before compact | Preserve context |
| Notification | User notified | Logging, reactions |

Other events: Setup, Interrupt, PreSkillShellCommand, UserPromptExpansion, PermissionRequest, PermissionDenied, PostToolUseFailure, PostToolBatch, MessageDisplay, SubagentStart, TaskCreated, TaskCompleted, StopFailure, TeammateIdle, InstructionsLoaded, ConfigChange, CwdChanged, DirectoryAdded, FileChanged, WorktreeCreate, WorktreeRemove, PostCompact, PreModelSwitch, PostModelSwitch, Elicitation, ElicitationResult.

### Best Practices

**DO:**
- ✅ Use prompt-based hooks for complex logic
- ✅ Use <PLUGIN_ROOT> for portability
- ✅ Validate all inputs in command hooks
- ✅ Quote all bash variables
- ✅ Set appropriate timeouts
- ✅ Return structured JSON output
- ✅ Test hooks thoroughly

**DON'T:**
- ❌ Use hardcoded paths
- ❌ Trust user input without validation
- ❌ Create long-running hooks
- ❌ Rely on hook execution order
- ❌ Modify global state unpredictably
- ❌ Log sensitive information

## Additional Resources

### Reference Files

For detailed patterns and advanced techniques, consult:

- **`references/patterns.md`** - Common hook patterns (8+ proven patterns)
- **`references/migration.md`** - Migrating from basic to advanced hooks
- **`references/advanced.md`** - Advanced use cases and techniques

### Example Hook Scripts

Working examples in `examples/`:

- **`validate-write.sh`** - File write validation example
- **`validate-bash.sh`** - Bash command validation example
- **`load-context.sh`** - SessionStart context loading example

### Utility Scripts

Development tools in `scripts/`:

- **`test-hook.sh`** - Test hooks with sample input before deployment
- **`hook-linter.sh`** - Check hook scripts for common issues and best practices

### External Resources

- **Official Docs**: https://code.claude.com/docs/en/hooks
- **Examples**: See security-guidance plugin in marketplace
- **Testing**: Use `claude --debug` for detailed logs
- **Validation**: Use `jq` to validate hook JSON output

## Implementation Workflow

To implement hooks in a plugin:

1. Identify events to hook into (PreToolUse, Stop, SessionStart, etc.)
2. Decide between prompt-based (flexible) or command (deterministic) hooks
3. Write hook configuration in `hooks/hooks.json`
4. For command hooks, create hook scripts
5. Use <PLUGIN_ROOT> for all file references
6. Validate the plugin with `claude plugin validate <plugin folder>` and `/expert-forger:forge-scan <plugin folder>`, which finds hooks that would load in part or not at all
7. Test hooks with `scripts/test-hook.sh` before deployment
8. Test in Claude Code with `claude --debug`
9. Document hooks in plugin README

Focus on prompt-based hooks for most use cases. Reserve command hooks for performance-critical or deterministic checks.

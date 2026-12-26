---
name: hook-development
description: This skill should be used when the user asks to "create a hook", "add a PreToolUse/PostToolUse/Stop hook", "validate tool use", "implement prompt-based hooks", "use ${CLAUDE_PLUGIN_ROOT}", "set up event-driven automation", "block dangerous commands", or mentions hook events (PreToolUse, PostToolUse, Stop, SubagentStop, SessionStart, SessionEnd, UserPromptSubmit, PreCompact, Notification). Provides comprehensive guidance for creating and implementing Claude Code plugin hooks with focus on advanced prompt-based hooks API.
---

# Hook Development for Claude Code Plugins

> **Paths in this guide:** `<PLUGIN_ROOT>`, `<PLUGIN_DATA>` and `<PROJECT_DIR>` stand for variables: write a dollar sign followed by `{CLAUDE_PLUGIN_ROOT}`, `{CLAUDE_PLUGIN_DATA}` or `{CLAUDE_PROJECT_DIR}`. `<ARGUMENTS>` stands for a dollar sign followed by `ARGUMENTS`. They are not written out here because Claude Code would fill in the folders of this machine when it loads the guide. Files under `references/` and `examples/` show the real form.

Hooks are event-driven automation that runs in response to Claude Code events: to validate operations, enforce policies, add context and integrate external tools.

## Hook Types

### Prompt-Based Hooks (Recommended)

An LLM decides. Use them for most cases; reserve command hooks for performance-critical or deterministic checks.

```json
{
  "type": "prompt",
  "prompt": "Evaluate if this tool use is appropriate: <ARGUMENTS>",
  "timeout": 30
}
```

**Supported events:** PreToolUse, PostToolUse, PostToolUseFailure, PostToolBatch, PermissionRequest, PermissionDenied, UserPromptSubmit, UserPromptExpansion, Stop, SubagentStop, TaskCreated, TaskCompleted, TeammateIdle (on PermissionDenied the output is discarded)

The model answers `{"ok": true}` or `{"ok": false, "reason": "..."}`; `<ARGUMENTS>` is replaced by the hook input JSON. On PreToolUse and PostToolUse, `ok: false` ends the turn unless the hook sets `continueOnBlock: true`. On Stop and SubagentStop it is the other way round: `ok: false` makes Claude go on, with the reason as its next instruction.

### Command Hooks

Run a command for fast deterministic checks (a size, a fixed list), file system operations, and external tools that answer yes or no. A text pattern is a poor judge of intent: one that looks for `rm -rf` misses `rm -fr` and `rm -r -f`. Describe such a rule to a prompt hook as a list of criteria instead. Both can watch the same tool: they run at the same time, and neither can spare the other.

```json
{
  "type": "command",
  "command": "bash \"<PLUGIN_ROOT>\"/scripts/validate.sh",
  "timeout": 60
}
```

### Other Types and Fields

- `http`: POST the event JSON to a `url`
- `mcp_tool`: call a `tool` on a configured MCP `server`
- `agent`: a subagent with tools (Read, Grep, Glob) verifies the `prompt` before deciding (experimental)

Command hooks also accept `async: true` (run in the background, cannot block) and, with `http` hooks, `onFailure: "block"`. Tool events accept `if` (one permission rule, such as `"Bash(git *)"`).

- `args`: a list. `command` is then run directly, without a shell, and each element is one argument, so a path with spaces needs no quotes.
- `asyncRewake: true`: runs in the background and wakes Claude when the hook exits 2. `shell`: `"bash"` or `"powershell"` (ignored with `args`).
- `statusMessage`: the spinner text while the hook runs. `once: true` removes a hook after its first successful run, and only counts in skill frontmatter.

**Default timeouts:** `command`, `http` and `mcp_tool` hooks 600s (30s on UserPromptSubmit, PreModelSwitch and PostModelSwitch; 10s on MessageDisplay), `prompt` hooks 30s, `agent` hooks 60s. SessionEnd hooks share a 1.5s budget.

## Configuration Formats

**Plugin hooks** go in `hooks/hooks.json`, in a required `hooks` wrapper around the events; `description` is optional. Plugin hooks merge with the user's hooks and run in parallel.

```json
{
  "description": "Validation hooks (optional)",
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Write|Edit",
        "hooks": [
          {
            "type": "prompt",
            "prompt": "Validate file write safety. <ARGUMENTS>",
            "continueOnBlock": true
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

**Settings** (user, project or local settings file): the events go under the `hooks` key, next to your other settings.

The examples below show the event map that goes under the `hooks` key. In plugin hooks files and in settings files alike, wrap them in `{"hooks": {...}}`.

## Hook Events

| Event | When | Use For |
|-------|------|---------|
| PreToolUse | Before any tool runs | Approve, deny or modify the call |
| PostToolUse | After a tool completes | Feedback, logging |
| UserPromptSubmit | User submits a prompt | Add context, validate, block |
| Stop | Main agent considers stopping | Completeness check |
| SubagentStop | Subagent considers stopping | Check the task is done (like Stop) |
| SessionStart | Session begins or resumes | Load context, set environment |
| SessionEnd | Session ends | Cleanup, logging, state preservation |
| PreCompact | Before context compaction | React to it or block it |
| Notification | Claude sends a notification | Logging, reactions |

Other events: Setup, Interrupt, PreSkillShellCommand, UserPromptExpansion, PermissionRequest, PermissionDenied, PostToolUseFailure, PostToolBatch, MessageDisplay, SubagentStart, TaskCreated, TaskCompleted, StopFailure, TeammateIdle, InstructionsLoaded, ConfigChange, CwdChanged, DirectoryAdded, FileChanged, WorktreeCreate, WorktreeRemove, PostCompact, PreModelSwitch, PostModelSwitch, Elicitation, ElicitationResult.

### PreToolUse

```json
{
  "PreToolUse": [
    {
      "matcher": "Write|Edit",
      "hooks": [
        {
          "type": "prompt",
          "prompt": "Validate file write safety. Check: system paths, credentials, path traversal, sensitive content. Respond {\"ok\": true} to allow, or {\"ok\": false, \"reason\": \"...\"} to deny. <ARGUMENTS>",
          "continueOnBlock": true
        }
      ]
    }
  ]
}
```

**Output of command hooks:**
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

- Exit 0: plain stdout goes to the debug log
- Exit 2: stderr fed back to Claude (the tool already ran)
- `hookSpecificOutput.additionalContext` is added to Claude's context; `systemMessage` is shown to the user

### Stop and SubagentStop

**Decision output of command hooks** (omit `decision` to allow the stop):
```json
{
  "decision": "block",
  "reason": "Required when blocking: why Claude should continue",
  "systemMessage": "Warning shown to the user"
}
```

After Stop hooks have continued the turn 8 times in a row without a tool call, Claude Code ends it anyway (`CLAUDE_CODE_STOP_HOOK_BLOCK_CAP` raises the limit). A command hook that blocks should let the stop pass when `stop_hook_active` is true.

### SessionStart and PreCompact

SessionStart supports only `command` and `mcp_tool` hooks; matcher values are `startup`, `resume`, `clear`, `compact` and `fork`. To re-add context after compaction, use a SessionStart hook with matcher `compact`.

Persist environment variables for the session:
```bash
echo "export PROJECT_TYPE=nodejs" >> "$CLAUDE_ENV_FILE"
```

## Output, Exit Codes and Input

Standard output, all hooks:

```json
{
  "continue": true,
  "suppressOutput": false,
  "systemMessage": "Warning shown to the user"
}
```

- `continue`: if false, halt processing (default true)
- `suppressOutput`: accepted but has no effect
- `systemMessage`: warning shown to the user (to give Claude context, use `hookSpecificOutput.additionalContext`)

Exit codes:

- `0`: success. A JSON object on stdout is applied; plain stdout goes to the debug log, except on UserPromptSubmit, UserPromptExpansion, SessionStart and PostModelSwitch, where it is added to Claude's context
- `2`: blocking error on events that can block (the stderr text is the reason)
- Other: non-blocking error, the action goes ahead

Input is JSON on stdin (prompt and agent hooks get it through `<ARGUMENTS>`). Common fields: `session_id`, `transcript_path`, `cwd`, `permission_mode`, `hook_event_name`. Event-specific fields:

- **PreToolUse:** `tool_name`, `tool_input`, `tool_use_id`
- **PostToolUse:** `tool_name`, `tool_input`, `tool_response`, `tool_use_id`
- **UserPromptSubmit:** `prompt`
- **Stop/SubagentStop:** `stop_hook_active`, `last_assistant_message`

## Environment Variables

Available in all command hooks:

- `$CLAUDE_PROJECT_DIR`: project root
- `$CLAUDE_PLUGIN_ROOT`: plugin directory; use it for every file reference, never a hardcoded path
- `$CLAUDE_PLUGIN_DATA`: plugin data directory that survives plugin updates
- `$CLAUDE_ENV_FILE`: SessionStart, Setup, CwdChanged and FileChanged only: persist env vars here
- `$CLAUDE_CODE_REMOTE`: `"true"` in remote web environments

## Matchers

- One tool `Write`; a list `Read|Write|Edit`; all tools `*`; Bash only `Bash`
- All MCP tools `mcp__.*`; one plugin's MCP tools `mcp__plugin_asana_.*`; all MCP delete tools `mcp__.*__delete.*`

Matchers are case-sensitive. A matcher with only letters, digits, `_`, `-`, spaces, `,` and `|` is an exact name or list of names; any other character makes it an unanchored JavaScript regex. Some events (Stop, UserPromptSubmit and others) have no matcher support and ignore it.

## Writing Safe, Independent Hooks

- Validate every input field in command hooks (path traversal, sensitive files such as `.env`), quote every bash variable, and do not log sensitive information.
- All matching hooks run **in parallel**: they do not see each other's output and their order is not deterministic. Design each to stand alone.
- Keep hooks short and set timeouts.
- To make a hook opt-in, let the script exit 0 unless a flag file or a config setting enables it, and document the switch in the plugin README.

## Lifecycle, Debugging and Workflow

- Edits to hooks in settings files are normally picked up automatically by the file watcher. Plugin hook changes need `/reload-plugins` or a new session. `/hooks` shows the loaded hooks.
- At startup, invalid JSON in hooks.json causes a loading failure, and syntax errors are reported in debug mode. A missing script is a non-blocking hook error when the hook fires.
- `claude --debug` logs hook registration, execution, input/output JSON and timing to `~/.claude/debug/<session-id>.txt`, not to the terminal.
- Run a command hook by hand, then check its exit code and pipe its output through `jq .`:
  ```bash
  echo '{"tool_name": "Write", "tool_input": {"file_path": "/test"}}' | bash "<PLUGIN_ROOT>"/scripts/validate.sh
  ```

To add hooks to a plugin: pick the events and the hook types, write `hooks/hooks.json` and the scripts, validate with `claude plugin validate <plugin folder>` and `/expert-forger:forge-scan <plugin folder>` (which finds hooks that would load in part or not at all), test the scripts, try them with `claude --debug`, and document them in the plugin README.

## Additional Resources

Open when needed:

- [references/patterns.md](references/patterns.md): for a ready pattern (security, tests, build, context loading, MCP, asking the user, linting, flag-file and config-driven hooks)
- [references/advanced.md](references/advanced.md): for caching, state shared across events, external systems, security scripts, testing
- [examples/validate-write.sh](examples/validate-write.sh): when guarding file writes
- [examples/validate-bash.sh](examples/validate-bash.sh): when guarding Bash commands
- [examples/load-context.sh](examples/load-context.sh): when writing a SessionStart context loader
- [scripts/test-hook.sh](scripts/test-hook.sh): to run a hook on sample input before deployment. `test-hook.sh --create-sample PreToolUse > in.json` writes an input; `test-hook.sh -v -t 30 HOOK in.json` runs the hook with it for at most 30 seconds and shows its output, exit code and time
- [scripts/hook-linter.sh](scripts/hook-linter.sh): to check one or more shell hook scripts for common issues; it finds unquoted variables only where `shellcheck` is installed

Official docs: https://code.claude.com/docs/en/hooks. A further example is the security-guidance plugin in the marketplace.

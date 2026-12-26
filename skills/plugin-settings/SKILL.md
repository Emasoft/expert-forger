---
name: plugin-settings
description: This skill should be used when the user asks about "plugin settings", "store plugin configuration", "user-configurable plugin", ".local.md files", "plugin state files", "read YAML frontmatter", "per-project plugin settings", or wants to make plugin behavior configurable. Documents the .claude/plugin-name.local.md pattern for storing plugin-specific configuration with YAML frontmatter and markdown content.
---

# Plugin Settings Pattern for Claude Code Plugins

## Overview

Plugins can store user-configurable settings and state in `.claude/plugin-name.local.md` files within the project directory: YAML frontmatter for structured configuration, a markdown body for prompts or additional context.

- Location: `.claude/plugin-name.local.md` in the project root; match the plugin name exactly
- Purpose: per-project plugin configuration and state
- Usage: read from hooks, commands, and agents
- Lifecycle: user-managed (not in git, should be in `.gitignore`)

## Asking the User for Options (userConfig)

The supported way to ask a user for plugin options is `userConfig` in `plugin.json`: Claude Code prompts for the values when the plugin is enabled. Use the `.local.md` pattern below as the alternative for per-project settings or state that a plugin writes itself.

```json
{
  "userConfig": {
    "api_token": {
      "type": "string",
      "title": "API token",
      "description": "API authentication token",
      "sensitive": true
    }
  }
}
```

- `type` (`string`, `number`, `boolean`, `directory` or `file`), `title` and `description` are required; `required`, `default`, `options`, `multiple`, `min` and `max` are optional
- Read a value as `${user_config.KEY}` in MCP and LSP server config, exec-form hook `args`, and skill and agent content (non-sensitive values only there)
- Hook processes also get `CLAUDE_PLUGIN_OPTION_<KEY>`; shell-form hook commands must use it, because `${user_config.*}` is rejected there
- Non-sensitive values are saved under `pluginConfigs` in the user settings, sensitive ones in secure storage

## File Structure

**.claude/my-plugin.local.md:**
```markdown
---
enabled: true
strict_mode: false
max_retries: 3
allowed_extensions: [".js", ".ts", ".tsx"]
---

# Additional Context

Task descriptions, instructions, prompts to feed back to Claude, or notes.
```

[Example settings files](examples/example-settings.md): open for templates (basic, advanced, agent state, feature flags).

## Reading Settings Files

### From Hooks (Bash Scripts)

Quick exit if the file is missing, parse the frontmatter, check `enabled`:

```bash
#!/bin/bash
set -euo pipefail

STATE_FILE="${CLAUDE_PROJECT_DIR:-.}/.claude/my-plugin.local.md"

# Quick exit if file doesn't exist
if [[ ! -f "$STATE_FILE" ]]; then
  exit 0  # Plugin not configured, skip
fi

# Parse YAML frontmatter (between the first two --- markers)
FRONTMATTER=$(awk '/^---$/{if (++n == 2) exit; next} n == 1' "$STATE_FILE")

# Extract individual fields, without surrounding double quotes
ENABLED=$(echo "$FRONTMATTER" | sed -n 's/^enabled: *//p' | sed 's/^"\(.*\)"$/\1/')
STRICT_MODE=$(echo "$FRONTMATTER" | sed -n 's/^strict_mode: *//p' | sed 's/^"\(.*\)"$/\1/')

if [[ "$ENABLED" != "true" ]]; then
  exit 0  # Disabled
fi

if [[ "$STRICT_MODE" == "true" ]]; then
  :  # apply strict validation here
fi
```

The markdown body is everything after the second marker:

```bash
BODY=$(awk 'n >= 2; /^---$/{n++}' "$STATE_FILE")
```

The check of `enabled` lets a user switch a hook on or off without editing hooks.json. No restart is needed: a hook reads the file on each run, a command the next time it is used.

- [Settings-reading hook](examples/read-settings-hook.sh): open for a complete working hook.
- [Parsing techniques](references/parsing-techniques.md): open for lists, numbers, defaults, validation, atomic updates, `yq`, edge cases and debugging.

### From Commands and Agents

They need no parser: the command or agent text tells Claude to check for `.claude/my-plugin.local.md`, read it with the Read tool (a command lists it in `allowed-tools`), parse the YAML frontmatter and adapt its behavior to the fields, such as `enabled` or `mode` (strict, standard, lenient).

## Values That Reach Another Program

Agent state can live in the settings file (**.claude/multi-agent-swarm.local.md** with `agent_name`, `task_number`, `coordinator_session`, ...) and be read by hooks to coordinate agents. After extracting `FRONTMATTER` as above:

```bash
# Quotes and a trailing comment belong to YAML, not to the value
unyaml() { sed -e 's/[[:space:]]#.*$//' -e 's/[[:space:]]*$//' -e 's/^"\(.*\)"$/\1/' -e "s/^'\(.*\)'\$/\1/"; }
AGENT_NAME=$(echo "$FRONTMATTER" | sed -n 's/^agent_name: *//p' | unyaml)
COORDINATOR=$(echo "$FRONTMATTER" | sed -n 's/^coordinator_session: *//p' | unyaml)

# This text is typed into another session and sent with Enter, and anyone who can write the project can write the file.
# A refusal is said with systemMessage, because stderr of a hook that exits 0 goes to the debug log only
if ! [[ "$AGENT_NAME" =~ ^[[:alnum:]._/-]+$ && "$COORDINATOR" =~ ^[A-Za-z0-9_-]+$ ]]; then
  echo '{"systemMessage": "multi-agent-swarm: unsafe agent_name or coordinator_session in the settings file, no notification sent"}'
  exit 0
fi

# Send notification to coordinator. -l types the text as text, never as key names, so Enter goes in a call of its own
tmux send-keys -t "$COORDINATOR" -l "Agent $AGENT_NAME completed task"
tmux send-keys -t "$COORDINATOR" Enter
```

[Real-world examples](references/real-world-examples.md): open for the complete multi-agent-swarm (notifications) and ralph-loop (the body as the prompt of a stop-hook loop) implementations, with file creation and updates.

## Creating Settings Files

A setup command asks the user for preferences, writes `.claude/my-plugin.local.md` with YAML frontmatter, says that the settings are saved, and says that new values apply on the next hook run (no restart needed). The plugin README gives a template of the file, says to add it to `.gitignore`, and says how edits apply.

[Setup command](examples/create-settings-command.md): open for a complete command with AskUserQuestion.

## Rules

**Gitignore.** Always add, and document this in the plugin README:

```gitignore
.claude/*.local.md
.claude/*.local.json
```

Keep the file in `.claude/` and nowhere else, and never leave out `.local`: it might be committed.

**Defaults.** Provide sensible defaults when the file or a field is missing.

**Validation and security.**
- Validate values before use (numbers with `^[0-9]+$` and a range; on a bad value warn and use the default)
- Escape quotes in user input before writing it into the file
- Reject file paths from settings that contain `..`
- Settings files are readable by the user only (`chmod 600`), not committed, not shared between users

**When changes apply.** Hook scripts read the settings file each time they run, so edits apply on the next event without a restart. Changes to a plugin's hook configuration (not to this file) need `/reload-plugins` or a new session.

## Utility Scripts

- [validate-settings.sh](scripts/validate-settings.sh): run it on a settings file to check markers, frontmatter and boolean fields.
- [parse-frontmatter.sh](scripts/parse-frontmatter.sh): run it to print the frontmatter or one field.

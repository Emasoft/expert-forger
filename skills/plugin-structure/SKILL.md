---
name: plugin-structure
description: This skill should be used when the user asks to "create a plugin", "scaffold a plugin", "understand plugin structure", "organize plugin components", "set up plugin.json", "use ${CLAUDE_PLUGIN_ROOT}", "add commands/agents/skills/hooks", "configure auto-discovery", or needs guidance on plugin directory layout, manifest configuration, component organization, file naming conventions, or Claude Code plugin architecture best practices.
---

# Plugin Structure for Claude Code

> **Paths in this guide:** `<PLUGIN_ROOT>`, `<PLUGIN_DATA>` and `<PROJECT_DIR>` stand for variables: write a dollar sign followed by `{CLAUDE_PLUGIN_ROOT}`, `{CLAUDE_PLUGIN_DATA}` or `{CLAUDE_PROJECT_DIR}`. They are not written out here because Claude Code would fill in the folders of this machine when it loads the guide. Files under `references/` and `examples/` show the real form.

## Overview

Claude Code plugins follow a standardized directory structure with automatic component discovery. Understanding this structure enables creating well-organized, maintainable plugins that integrate seamlessly with Claude Code.

**Key concepts:**
- Conventional directory layout for automatic discovery
- Manifest-driven configuration in `.claude-plugin/plugin.json`
- Component-based organization (commands, agents, skills, hooks)
- Portable path references using `<PLUGIN_ROOT>`
- Explicit vs. auto-discovered component loading

## Directory Structure

Every Claude Code plugin follows this organizational pattern:

```
plugin-name/
├── .claude-plugin/
│   └── plugin.json          # Optional: Plugin manifest
├── commands/                 # Flat command files (.md); prefer skills/ for new plugins
├── agents/                   # Subagent definitions (.md files)
├── skills/                   # Agent skills (subdirectories)
│   └── skill-name/
│       └── SKILL.md         # Required for each skill
├── hooks/
│   └── hooks.json           # Event handler configuration
├── .mcp.json                # MCP server definitions
├── .lsp.json                # LSP server definitions
├── settings.json            # Defaults: only agent and subagentStatusLine
├── bin/                      # Executables put on the Bash tool PATH
├── workflows/                # Workflow .js files
├── output-styles/            # Output style .md files
├── themes/                   # Theme JSON files
├── monitors/monitors.json    # Background monitors
└── scripts/                 # Helper scripts and utilities
```

**Critical rules:**

1. **Manifest location**: The `plugin.json` manifest MUST be in `.claude-plugin/` directory
2. **Component locations**: All component directories (commands, agents, skills, hooks) MUST be at plugin root level, NOT nested inside `.claude-plugin/`
3. **Optional components**: Only create directories for components the plugin actually uses
4. **Naming convention**: Use kebab-case for all directory and file names

## Plugin Manifest (plugin.json)

The manifest defines plugin metadata and configuration. Located at `.claude-plugin/plugin.json`:

### Required Fields

```json
{
  "name": "plugin-name"
}
```

**Name requirements:**
- Use kebab-case format (lowercase with hyphens)
- Must be unique across installed plugins
- No spaces, `@`, `:` or path separators
- Names starting with `claude-`, `anthropic-`, `anthropics-` or `cc-plugin-` are rejected by `claude plugin validate`
- Example: `code-review-assistant`, `test-runner`, `api-docs`

### Recommended Metadata

```json
{
  "name": "plugin-name",
  "version": "1.0.0",
  "description": "Brief explanation of plugin purpose",
  "author": {
    "name": "Author Name",
    "email": "author@example.com",
    "url": "https://example.com"
  },
  "homepage": "https://docs.example.com",
  "repository": "https://github.com/user/plugin-name",
  "license": "MIT",
  "keywords": ["testing", "automation", "ci-cd"]
}
```

**Version format**: Semantic versioning (MAJOR.MINOR.PATCH) is recommended but not checked. Setting `version` keeps users on that version until you change it
**Keywords**: Use for plugin discovery and categorization

### Component Path Configuration

Specify custom paths for components (each key replaces, adds to, or merges with its default location):

```json
{
  "name": "plugin-name",
  "commands": "./custom-commands",
  "agents": ["./custom-agents/reviewer.md", "./custom-agents/tester.md"],
  "hooks": "./config/hooks.json",
  "mcpServers": "./.mcp.json"
}
```

**Important**: `commands`, `agents`, `outputStyles`, `workflows`, `experimental.themes` and `experimental.monitors` replace their default folder. `skills` adds to `skills/`. `hooks`, `mcpServers` and `lspServers` merge with their default file. `agents` entries must be `.md` files.

**Path rules:**
- Must be relative to plugin root
- Must start with `./`
- Cannot use absolute paths
- Support arrays for multiple locations

**Other keys**: `displayName`, `metadata`, `defaultEnabled`, `dependencies`, `settings`, `skills`, `lspServers`, `outputStyles`, `workflows`, `channels`, `types` (mods), `experimental` (`themes`, `monitors`, `evals`) and `userConfig` (values Claude Code asks the user for; referenced as `${user_config.KEY}`).

## Component Organization

### Commands

**Location**: `commands/` directory
**Format**: Markdown files with YAML frontmatter
**Auto-discovery**: All `.md` files in `commands/` load automatically

**Example structure**:
```
commands/
├── review.md        # /plugin-name:review
├── test.md          # /plugin-name:test
└── deploy.md        # /plugin-name:deploy
```

**File format**:
```markdown
---
description: Command description
---

Command implementation instructions...
```

**Usage**: A command runs as `/plugin-name:command`. Commands and skills are one mechanism; `commands/*.md` still works, but use `skills/` for new plugins

### Agents

**Location**: `agents/` directory
**Format**: Markdown files with YAML frontmatter
**Auto-discovery**: All `.md` files in `agents/`, including subfolders, load automatically

**Example structure**:
```
agents/
├── code-reviewer.md
├── test-generator.md
└── refactorer.md
```

**File format**:
```markdown
---
name: code-reviewer
description: "Agent role and when to use it"
tools: Read, Grep, Glob
---

Detailed agent instructions and knowledge...
```

**Usage**: Users can invoke agents with `@agent-plugin-name:agent-name`, or Claude Code selects them automatically based on task context

**Frontmatter**: `name`, `description`, `model`, `effort`, `maxTurns`, `tools`, `disallowedTools`, `skills`, `memory`, `background`, `omitClaudeMd`, `isolation` (`worktree` only), `color` (red, blue, green, yellow, purple, orange, pink, cyan). `permissionMode`, `hooks`, `mcpServers` and `initialPrompt` are ignored in plugin agents. `tools` is a comma-separated string or a list; without `Skill` the agent cannot invoke skills, and without `Agent` it cannot delegate

### Skills

**Location**: `skills/` directory with subdirectories per skill
**Format**: Each skill in its own directory with `SKILL.md` file
**Auto-discovery**: All `SKILL.md` files in skill subdirectories load automatically

**Example structure**:
```
skills/
├── api-testing/
│   ├── SKILL.md
│   ├── scripts/
│   │   └── test-runner.py
│   └── references/
│       └── api-spec.md
└── database-migrations/
    ├── SKILL.md
    └── examples/
        └── migration-template.sql
```

**SKILL.md format**:
```markdown
---
name: api-testing
description: When to use this skill
---

Skill instructions and guidance...
```

**Supporting files**: Skills can include scripts, references, examples, or assets in subdirectories

**Usage**: Claude Code activates skills based on task context matching the description; users can also run `/plugin-name:skill-name`

### Hooks

**Location**: `hooks/hooks.json` or inline in `plugin.json`
**Format**: JSON configuration defining event handlers
**Registration**: Hooks register automatically when plugin enables

**Example structure**:
```
hooks/
├── hooks.json           # Hook configuration
└── scripts/
    ├── validate.sh      # Hook script
    └── check-style.sh   # Hook script
```

**Configuration format**:
```json
{
  "hooks": {
    "PreToolUse": [{
      "matcher": "Write|Edit",
      "hooks": [{
        "type": "command",
        "command": "bash \"<PLUGIN_ROOT>/hooks/scripts/validate.sh\"",
        "timeout": 30
      }]
    }]
  }
}
```

The top-level `"hooks"` key is required in `hooks/hooks.json`; a file with only the event map fails to load. An inline object in `plugin.json` is the event map itself.

**Common events** (see the hooks reference for the full list): PreToolUse, PostToolUse, Stop, SubagentStop, SessionStart, SessionEnd, UserPromptSubmit, PreCompact, Notification

**Hook types**: `command`, `http`, `mcp_tool`, `prompt`, `agent`. A `modules` key in the same file lists JavaScript hook modules (a mod).

**Usage**: Hooks execute automatically in response to Claude Code events

### MCP Servers

**Location**: `.mcp.json` at plugin root or inline in `plugin.json`
**Format**: JSON configuration for MCP server definitions
**Auto-start**: Servers start automatically when plugin enables

**Example format**:
```json
{
  "mcpServers": {
    "server-name": {
      "command": "node",
      "args": ["<PLUGIN_ROOT>/servers/server.js"],
      "env": {
        "API_KEY": "${API_KEY}"
      }
    }
  }
}
```

**Usage**: MCP servers integrate seamlessly with Claude Code's tool system

## Portable Path References

### <PLUGIN_ROOT>

Use the `<PLUGIN_ROOT>` variable for all intra-plugin path references. `<PLUGIN_DATA>` is a directory that survives updates (dependencies, caches, state) and `<PROJECT_DIR>` is the project root:

```json
{
  "command": "bash \"<PLUGIN_ROOT>/scripts/run.sh\""
}
```

**Why it matters**: Plugins install in different locations depending on:
- User installation method (marketplace, local, npm)
- Operating system conventions
- User preferences

**Where to use it**:
- Hook command paths
- MCP server command arguments
- Script execution references
- Resource file paths

**Never use**:
- Hardcoded absolute paths (`/Users/name/plugins/...`)
- Relative paths from working directory (`./scripts/...` in commands)
- Home directory shortcuts (`~/plugins/...`)

### Path Resolution Rules

**In manifest JSON fields** (hooks, MCP servers):
```json
"command": "\"<PLUGIN_ROOT>/scripts/tool.sh\""
```

**In component files** (commands, agents, skills):
```markdown
Reference scripts at: <PLUGIN_ROOT>/scripts/helper.py
```

**In executed scripts**:
```bash
#!/bin/bash
# Exported to hook, MCP and LSP processes, not to commands Claude runs through the Bash tool
source "<PLUGIN_ROOT>/lib/common.sh"
```

## File Naming Conventions

### Component Files

**Commands**: Use kebab-case `.md` files
- `code-review.md` → `/plugin-name:code-review`
- `run-tests.md` → `/plugin-name:run-tests`
- `api-docs.md` → `/plugin-name:api-docs`

**Agents**: Use kebab-case `.md` files describing role
- `test-generator.md`
- `code-reviewer.md`
- `performance-analyzer.md`

**Skills**: Use kebab-case directory names
- `api-testing/`
- `database-migrations/`
- `error-handling/`

### Supporting Files

**Scripts**: Use descriptive kebab-case names with appropriate extensions
- `validate-input.sh`
- `generate-report.py`
- `process-data.js`

**Documentation**: Use kebab-case markdown files
- `api-reference.md`
- `migration-guide.md`
- `best-practices.md`

**Configuration**: Use standard names
- `hooks.json`
- `.mcp.json`
- `plugin.json`

## Auto-Discovery Mechanism

Claude Code automatically discovers and loads components:

1. **Plugin manifest**: Reads `.claude-plugin/plugin.json` when plugin enables
2. **Commands**: Scans `commands/` directory for `.md` files
3. **Agents**: Scans `agents/` directory for `.md` files
4. **Skills**: Scans `skills/` for subdirectories containing `SKILL.md`
5. **Hooks**: Loads configuration from `hooks/hooks.json` or manifest
6. **MCP servers**: Loads configuration from `.mcp.json` or manifest
7. **Others**: `.lsp.json`, `output-styles/`, `workflows/`, `themes/`, `monitors/monitors.json`, `bin/`, `settings.json`

**Discovery timing**:
- Plugin installation: Components register with Claude Code
- Plugin enable: Components become available for use
- No restart required: `/reload-plugins` applies changes in the running session

**Override behavior**: `commands` and `agents` paths in `plugin.json` replace the default folders; `skills` paths add to it

## Best Practices

### Organization

1. **Logical grouping**: Group related components together
   - Put test-related commands, agents, and skills together
   - Create subdirectories in `scripts/` for different purposes

2. **Minimal manifest**: Keep `plugin.json` lean
   - Only specify custom paths when necessary
   - Rely on auto-discovery for standard layouts
   - Use inline configuration only for simple cases

3. **Documentation**: Include README files
   - Plugin root: Overall purpose and usage
   - Component directories: Specific guidance
   - Script directories: Usage and requirements

### Naming

1. **Consistency**: Use consistent naming across components
   - If command is `test-runner`, name related agent `test-runner-agent`
   - Match skill directory names to their purpose

2. **Clarity**: Use descriptive names that indicate purpose
   - Good: `api-integration-testing/`, `code-quality-checker.md`
   - Avoid: `utils/`, `misc.md`, `temp.sh`

3. **Length**: Balance brevity with clarity
   - Commands: 2-3 words (`review-pr`, `run-ci`)
   - Agents: Describe role clearly (`code-reviewer`, `test-generator`)
   - Skills: Topic-focused (`error-handling`, `api-design`)

### Portability

1. **Always use <PLUGIN_ROOT>**: Never hardcode paths
2. **Test on multiple systems**: Verify on macOS, Linux, Windows
3. **Document dependencies**: List required tools and versions
4. **Avoid system-specific features**: Use portable bash/Python constructs

### Maintenance

1. **Version consistently**: Update version in plugin.json for releases
2. **Deprecate gracefully**: Mark old components clearly before removal
3. **Document breaking changes**: Note changes affecting existing users
4. **Test thoroughly**: Verify all components work after changes

## Common Patterns

### Minimal Plugin

Single command with no dependencies:
```
my-plugin/
├── .claude-plugin/
│   └── plugin.json    # Just name field
└── commands/
    └── hello.md       # Single command
```

### Full-Featured Plugin

Complete plugin with all component types:
```
my-plugin/
├── .claude-plugin/
│   └── plugin.json
├── commands/          # User-facing commands
├── agents/            # Specialized subagents
├── skills/            # Auto-activating skills
├── hooks/             # Event handlers
│   ├── hooks.json
│   └── scripts/
├── .mcp.json          # External integrations
└── scripts/           # Shared utilities (also optional: bin/, workflows/, output-styles/, themes/, monitors/)
```

### Skill-Focused Plugin

Plugin providing only skills:
```
my-plugin/
├── .claude-plugin/
│   └── plugin.json
└── skills/
    ├── skill-one/
    │   └── SKILL.md
    └── skill-two/
        └── SKILL.md
```

## Troubleshooting

**Component not loading**:
- Verify file is in correct directory with correct extension
- Check YAML frontmatter syntax (commands, agents, skills)
- Ensure skill has `SKILL.md` (not `README.md` or other name)
- Confirm plugin is enabled in Claude Code settings
- Run `claude plugin validate <plugin-dir>`

**Path resolution errors**:
- Replace all hardcoded paths with `<PLUGIN_ROOT>`
- Verify paths are relative and start with `./` in manifest
- Check that referenced files exist at specified paths
- Test with `echo $CLAUDE_PLUGIN_ROOT` in hook scripts

**Auto-discovery not working**:
- Confirm directories are at plugin root (not in `.claude-plugin/`)
- Check file naming follows conventions (kebab-case, correct extensions)
- Verify custom paths in manifest are correct
- Run `/reload-plugins` to reload plugin configuration

**Conflicts between plugins**:
- Use unique, descriptive component names
- Commands, agents and skills are already namespaced with the plugin name
- Document potential conflicts in plugin README
- No command prefixes are needed

## Additional Resources

- `references/manifest-reference.md`: every `plugin.json` field, path rules, validation errors
- `references/component-patterns.md`: layouts for commands, agents, skills, hooks and scripts as a plugin grows
- `examples/minimal-plugin.md`: one command and a manifest
- `examples/standard-plugin.md`: commands, agents, skills and hooks working together
- `examples/advanced-plugin.md`: subfolders, three MCP servers and hooks on several events

# Component Organization

How to lay out a plugin as it grows. Start flat, and add a level only when a folder has become hard to read.

Sections: When Components Load; Commands; Agents; Skills; Hooks; Shared Code; Optional Parts.

## When Components Load

Claude Code reads the manifest, if there is one, and then the default folders and the paths that the manifest names. That happens when a session loads the plugin; `/reload-plugins` applies changes in a running session.

## Commands

- Up to about 15 commands: all files directly in `commands/`.
- More, in clear groups: subfolders. Each adds a part to the name, with no entry in the manifest: `commands/ci/build.md` runs as `/plugin-name:ci:build`.
- Folders beside `commands/` have to be named, and the list replaces the default, so it names `./commands` too:

```json
{
  "commands": ["./commands", "./admin-commands", "./workflow-commands"]
}
```

## Agents

Every `.md` file in `agents/` loads, also in subfolders. An agent elsewhere loads only when the `agents` key lists its file; folders are not accepted there.

Give each agent one job that its description can state without "and": a role (`code-reviewer`), a technology (`terraform-expert`) or a stage (`rollback-manager`). If two descriptions fit the same request, it is not sure which agent starts.

## Skills

Each skill is a folder of its own with a `SKILL.md`:

```
skills/
└── api-testing/
    ├── SKILL.md        # what to do, and when to open which file below
    ├── references/     # details, read when needed
    ├── examples/       # to copy from
    ├── scripts/        # to run
    └── assets/         # templates that go into the output
```

Cut skills by what a user asks for (a topic, a tool, a workflow), not by the kind of file they hold.

## Hooks

One `hooks/hooks.json` with its scripts in `hooks/scripts/` is enough for most plugins; sort the scripts into subfolders before you split the file.

Several files are named in the manifest. They are merged with `hooks/hooks.json`, which loads by default and is then not needed:

```json
{
  "hooks": ["./hooks/pre-tool-use.json", "./hooks/stop.json"]
}
```

Each of these files wraps its events in a top-level `"hooks"` key.

## Shared Code

Code that several scripts use lies in one place, such as `lib/`, and is found by the variable of the plugin:

```bash
#!/bin/bash
source "${CLAUDE_PLUGIN_ROOT}/lib/test-utils.sh"
run_tests
```

The variable is set for hook, MCP and LSP processes. It is not set for a command that Claude runs with the Bash tool: a script started that way finds its neighbours by its own path (`"$(dirname "$0")/../lib/test-utils.sh"`).

## Optional Parts

A plugin with a core and extensions names every folder of commands and every agent file:

```json
{
  "commands": ["./core/commands", "./extensions/reports/commands"],
  "agents": ["./core/agents/planner.md", "./extensions/reports/agents/writer.md"]
}
```

If users want one part without the other, make two plugins, and let the second name the first in `dependencies`.

---
name: mcp-integration
description: This skill should be used when the user asks to "add MCP server", "integrate MCP", "configure MCP in plugin", "use .mcp.json", "set up Model Context Protocol", "connect external service", mentions "${CLAUDE_PLUGIN_ROOT} with MCP", or discusses MCP server types (SSE, stdio, HTTP, WebSocket). Provides comprehensive guidance for integrating Model Context Protocol servers into Claude Code plugins for external tool and service integration.
---

# MCP Integration for Claude Code Plugins

> **Paths in this guide:** `<PLUGIN_ROOT>`, `<PLUGIN_DATA>` and `<PROJECT_DIR>` stand for variables: write a dollar sign followed by `{CLAUDE_PLUGIN_ROOT}`, `{CLAUDE_PLUGIN_DATA}` or `{CLAUDE_PROJECT_DIR}`. They are not written out here because Claude Code would fill in the folders of this machine when it loads the guide. Files under `references/` and `examples/` show the real form.

A plugin's Model Context Protocol (MCP) servers give Claude Code tools for external services (databases, APIs, file systems), and can be bundled with the plugin.

## Configuration

**Method 1 (recommended, clearer for several servers): `.mcp.json` at the plugin root.** The server entries further down go under `mcpServers`:

```json
{
  "mcpServers": {
    "database-tools": {
      "command": "<PLUGIN_ROOT>/servers/db-server",
      "args": ["--config", "<PLUGIN_ROOT>/config.json"],
      "env": { "DB_URL": "${DB_URL}" }
    }
  }
}
```

**Method 2: a `mcpServers` field in `plugin.json`** with the same entries (one file, good for a simple single-server plugin).

## Server types

| Type | Transport | Best for | Auth |
|------|-----------|----------|------|
| stdio (no `type` needed) | child process, stdin/stdout | Local tools, custom or NPM-packaged servers | Env vars |
| `http` (recommended for remote) | HTTP | Hosted services, API backends | OAuth/headers |
| `sse` (deprecated) | HTTP + server-sent events | Hosted services that only expose an SSE endpoint | OAuth/headers |
| `ws` | WebSocket | Real-time, streaming, server push | Headers only, no OAuth |

```json
{
  "filesystem": {
    "command": "npx",
    "args": ["-y", "@modelcontextprotocol/server-filesystem", "/allowed/path"],
    "env": { "LOG_LEVEL": "debug" }
  },
  "api-service": {
    "type": "http",
    "url": "https://api.example.com/mcp",
    "headers": { "Authorization": "Bearer ${API_TOKEN}" }
  },
  "hosted-service": { "type": "sse", "url": "https://mcp.example.com/sse" },
  "realtime-service": {
    "type": "ws",
    "url": "wss://mcp.example.com/ws",
    "headers": { "Authorization": "Bearer ${TOKEN}" }
  }
}
```

- `"type": "streamable-http"` is an accepted alias of `http`.
- An entry with a `url` and no `type` is read as a stdio server: Claude Code skips it with an error.
- A `timeout` on a server entry, in milliseconds (at least 1000), caps each tool call of that server.

Open [references/server-types.md](references/server-types.md) for per-type lifecycle, best practices (stdio servers log to stderr), troubleshooting, a comparison matrix, multiple servers and migrating between types.

## Environment variable expansion

MCP configurations expand:
- `<PLUGIN_ROOT>`: the plugin folder; always use it for bundled files
- `${MY_API_KEY}`: variables from the user's shell; `${VAR:-default}` gives a fallback
- `<PLUGIN_DATA>` (persistent data folder), `<PROJECT_DIR>`
- `${user_config.KEY}`: values declared in `userConfig`

In a remote server's `url` and `headers`, Claude Code's own and cloud-provider credential variables (such as `ANTHROPIC_API_KEY`) read as empty.

## Authentication

- **OAuth** (`sse`/`http`, not `ws`): automatic, with no configuration beyond `type` and `url`. The user signs in from `/mcp` (or `claude mcp login <name>`).
- **Tokens:** `headers` with `${API_TOKEN}`.
- **stdio:** pass credentials in `env`.

Never hardcode or commit tokens, use HTTPS/WSS (not HTTP/WS), and document every required variable in the plugin README. Open [references/authentication.md](references/authentication.md) for OAuth settings (scopes, pre-registered apps) and troubleshooting, `headersHelper` scripts for changing tokens, multi-tenancy and mTLS.

## Tool names and permissions

**Format:** `mcp__plugin_<plugin-name>_<server-name>__<tool-name>`. In it, every character outside `A-Z a-z 0-9 _ -` becomes `_`. Example: plugin `asana`, server `asana`, tool `asana_create_task` gives `mcp__plugin_asana_asana__asana_create_task`.

The server itself is registered as `plugin:<plugin-name>:<server-name>` (use this name in `mcp_tool` hooks). Hook matchers must use the full `mcp__plugin_...` tool name.

A command's `allowed-tools` pre-approves tools (no permission prompt during the invoking turn; it does not restrict which tools are available). Name specific tools, not the wildcard `mcp__plugin_asana_asana__*`:

```markdown
---
allowed-tools: [
  "mcp__plugin_asana_asana__asana_create_task",
  "mcp__plugin_asana_asana__asana_search_tasks"
]
---
```

Open [references/tool-usage.md](references/tool-usage.md) when writing the commands or agents that call the tools: agent `tools` lists, call patterns, validation and error handling, result size limits, batching.

## Lifecycle

- Servers of enabled plugins connect at session startup. Enabling or disabling a plugin mid-session connects or disconnects its servers when the change applies.
- After configuration changes run `/reload-plugins` (interactive sessions) or start a new session.
- A remote server with a cached tool list shows `cached` and connects on first use.
- Tool definitions are deferred by default (MCP tool search) and loaded when Claude needs them.
- Dropped remote servers reconnect with backoff; stdio servers are not restarted automatically.

Commands should handle an unavailable server: give a fallback, tell the user, and give clear error messages for failed calls.

## Testing and debugging

1. Load the plugin locally (`claude --plugin-dir <plugin-folder>`).
2. Run `/mcp`: the server and its tools appear, with their exact names.
3. Test tool calls from commands, including connection and authentication failures.
4. Check `claude --debug` logs for connection attempts, tool discovery, authentication flows and tool call errors.

- **Server not connecting:** check the JSON syntax, the URL or command, the network, authentication and environment variables.
- **Tools not available:** check that the server connected and the names match exactly; `/reload-plugins` after config changes.
- **Authentication failing:** clear cached tokens, sign in again, check token scopes and variables.

## Example configurations

- [examples/stdio-server.json](examples/stdio-server.json): open for a local server (npx, bundled script, Python module)
- [examples/http-server.json](examples/http-server.json): open for token headers (GitHub with a personal access token, REST APIs)
- [examples/sse-server.json](examples/sse-server.json): open for a service that offers only SSE

External: https://code.claude.com/docs/en/mcp · https://modelcontextprotocol.io/ · SDK `@modelcontextprotocol/sdk`

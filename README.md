# expert-forger v0.3.0

A Claude Code plugin that turns a subject and/or corpus (docs, markdown, PDFs, API refs, rulebooks, other skills/agents) into a validated, security-gated expert agent plugin.

## Agents
| Agent | Model | Role |
|-------|-------|------|
| `expert-forger-agent` | inherit | Orchestrates SEARCH -> INGEST -> SECURITY GATE -> CHUNK -> INDEX -> DECIDE -> DRAFT -> VERIFY -> VALIDATE -> AUDIT |
| `forge-summarizer` | haiku | Batch chunk summaries when no API key |
| `forge-grader` | haiku | Independent rubric grade for AUDIT.md |
| `plugin-validator` | inherit | Bundled from plugin-dev: plugin validation |
| `skill-reviewer` | inherit | Bundled from plugin-dev: skill quality review |
| `agent-creator` | sonnet | Bundled from plugin-dev: generate agent files |

## Skills
Forge stages (one per use case, plus a router):
- `forge-router`: classify request, workspace, stage status, loop budget
- `forge-search`: sources, coverage targets, 150-source budget, provenance, licensing
- `forge-ingest`: ingest, OCR, chunk, index, summarize, token counts
- `forge-security-gate`: injection/malware sanitizer, secrets/PII, third-party scanners, quarantine
- `forge-decide`: KEEP/CONDENSE/MOVE_TO_SKILL/DROP/QUARANTINE, conflicts, versions, sizing
- `forge-draft`: manifest, agent, skills, router, README, VERIFY
- `forge-audit`: validation, skill review, rubric, AUDIT.md

Bundled plugin-dev authority (Apache-2.0, unmodified, see `third_party/plugin-dev/`): `plugin-structure`, `skill-development`, `agent-development`, `command-development`, `hook-development`, `mcp-integration`, `plugin-settings`.

## Commands
`/forge <subject-or-path> [name]`, `/forge-status [workspace]`, `/forge-scan <path>`, `/forge-audit <plugin-root>`.

## Hook
PreToolUse (Bash) guard: blocks executing files from `./forge/{sources,work,quarantine,vendor}`, `chmod +x` on downloads, and pipe-to-shell installs.

## Requirements
Python 3.9+ (stdlib only). Optional: `pdftotext`/`pypdf`, `tesseract`+`pdftoppm` (OCR), `tiktoken`, `ANTHROPIC_API_KEY` (Haiku summaries/grading), `jq` (plugin-dev shell validators), the Cisco/Snyk/NVIDIA scanners on PATH.

## Install
```bash
claude --plugin-dir ./expert-forger
```

## Validate
```bash
python3 skills/forge-audit/scripts/validate_plugin.py --strict .
python3 skills/forge-security-gate/scripts/secrets_scan.py .
```

## License
MIT for forge components; bundled plugin-dev components are Apache-2.0 (`third_party/plugin-dev/LICENSE`, `NOTICE`).

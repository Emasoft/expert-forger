---
name: forge-router
description: This skill should be used when the user asks to "forge an expert", "build an expert agent plugin", "where is my forge run", "resume the forge", "what stage is next", or starts any corpus-to-plugin job, so the Expert Forger can classify the request, pick the entry stage and route to the right stage skill.
version: 0.3.0
---

# Forge Router

Classify a forge request, set up the workspace, choose the entry stage and route each stage to its skill. Keep the loop state in files so a run can be resumed at any time.

## Step 1: Classify the Request

Match the request to exactly one mode:

| Mode | Signals | Entry stage |
|------|---------|-------------|
| CORPUS | Files uploaded or a path/URL list given | INGEST (run SEARCH only to fill coverage gaps) |
| SUBJECT | Only a topic named | SEARCH |
| MERGE | Existing skills or agent bodies supplied | INGEST (treat them as corpus) |
| REVALIDATE | "re-run validation", "audit again" on a forged plugin | VALIDATE |
| SELF | "validate the forger itself" | VALIDATE with the forger's own root |
| RESUME | "continue", "resume", a workspace already exists | The stage reported by `forge_status.py` |

When signals conflict (for example a topic plus a handful of files), choose CORPUS and plan a gap-filling SEARCH after INDEX.

## Step 2: Set Up the Workspace

Create `./forge/{sources,work,quarantine,out,vendor}` in the working directory. Never write inside the plugin's own directory. Copy uploads into `./forge/sources/` unchanged; record their origin with `harvest.py add --kind upload`.

Fetch plugin-dev early so drafting follows current guidance:

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/forge-audit/scripts/vendor_fetch.py --vendor ./forge/vendor
```

## Step 3: Check Status

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/forge-router/scripts/forge_status.py --workspace ./forge
```

The script lists each stage with its artifact and loop count and prints `NEXT:`. Run it at the start of every turn of a long job and after every stage.

## Step 4: Route

| Stage | Skill | Done when |
|-------|-------|-----------|
| SEARCH | `forge-search` | `coverage_check.py` exits 0 |
| INGEST, CHUNK, INDEX, SUMMARIZE | `forge-ingest` | chunks.jsonl, index.tsv, summaries.jsonl exist |
| SECURITY GATE | `forge-security-gate` | sanitize report written, hits triaged |
| DECIDE | `forge-decide` | decisions.tsv has no `prefill:review` rows |
| DRAFT, VERIFY | `forge-draft` | plugin tree assembled, no placeholders, facts spot-checked |
| VALIDATE, AUDIT | `forge-audit` | validator exit 0 (or 3 loops spent) and AUDIT.md written |

The security gate runs right after INGEST and again on outputs after DRAFT and after each fix loop.

## Step 5: Enforce the Loop Budget

When a stage fails, bump its counter before retrying:

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/forge-router/scripts/forge_status.py --workspace ./forge --bump VALIDATE
```

Exit code 3 means the stage has failed three times. Stop retrying, keep the best artifact, and record the failure under "Errors" in AUDIT.md. Return to the failing stage only, not to the start.

## Choosing the Output Shape

Decide early, refine after DECIDE:

- **Tiny subject** (corpus under ~5k tokens): agent only, no skills.
- **Single use case**: agent plus one skill holding references.
- **Several use cases**: one skill per use case plus a router skill inside the forged plugin, mirrored by the agent's routing table.
- **Agent over ~150k tokens**: split by the routing table into skills until the agent is under the limit.

Name the forged agent `<subject>-expert` unless the user supplies a name. Use kebab-case everywhere.

## Delegation

- Use the `forge-summarizer` agent (Haiku) for batch summaries when no API key is available to `summarize.py`.
- Use the `forge-grader` agent (Haiku) for the rubric grade when `grade_rubric.py` has no API key and the result must not be self-graded.
- Keep raw corpus out of the main context. Read only indexes, summaries, reports and line ranges named by reports.

## Reporting to the User

After each stage, report in two or three lines: what ran, the exit codes, counts, and the next stage. At the end, report the plugin path, validator and scanner results with exit codes, UNAVAILABLE tools, and the top gaps from AUDIT.md. Never report a pass that has no exit code behind it.

## Example Routes

- "Turn the PDFs I uploaded into an expert on our internal billing rules" → CORPUS. Workspace, copy uploads, INGEST with OCR check, gate, chunk with smaller chunks (rules), DECIDE, DRAFT one skill per rule family plus router, AUDIT. SEARCH only if the user allows public sources.
- "Forge an expert on Terraform AWS provider v5" → SUBJECT. SEARCH with targets official, guide, tutorial, qa, changelog; record version 5.x; skip older major versions except for a migration reference.
- "Merge these three agents into one Kubernetes expert" → MERGE. Each agent body is a source with `--kind official` only if written by the user's team; conflicts between agents are resolved in DECIDE and listed in AUDIT.md.
- "Re-run the audit on ./forge/out/k8s-expert" → REVALIDATE. Skip to forge-audit; do not touch decisions unless a validation fix requires it.
- "Validate the forger itself" → SELF. Run forge-audit against `${CLAUDE_PLUGIN_ROOT}` and report.

## Long Jobs and Context

Large corpora produce long runs. To keep context small:

- Persist every decision in files (decisions.tsv, conflicts.tsv, security.tsv) instead of conversation memory.
- After each stage, summarize results in two or three lines and drop details from working memory.
- On resume, run `forge_status.py` first and read only the artifacts for the next stage.

## Common Routing Mistakes

- Starting SEARCH when a corpus was supplied: wasted budget and possible conflicts with the user's material.
- Skipping the security gate on "trusted" uploads: every input is gated.
- Re-running from SEARCH after a validation failure: fix only the failing stage.
- Drafting before plugin-dev is vendored: the output then follows stale structure rules.

## Exit Checklist for the Whole Run

- [ ] `forge_status.py` prints `NEXT: COMPLETE`.
- [ ] No stage exceeded three loops, or the failure is recorded in AUDIT.md.
- [ ] AUDIT.md exists in the forged plugin and the rubric was graded (grader mode recorded).
- [ ] The forged plugin's own cross-references resolve: every routing-table skill and every referenced agent exists.
- [ ] The final report to the user lists the plugin path, exit codes, UNAVAILABLE tools and gaps.

## Additional Resources

- `references/scripts.md`: every script across all forge skills, with flags and outputs
- `scripts/forge_status.py`: stage status and loop counter

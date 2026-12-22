---
name: forge-decide
description: This skill should be used when the user asks to "decide what to keep", "triage the chunks", "resolve conflicting sources", "handle multiple API versions", "split the expert into skills", or when the Expert Forger runs the DECIDE stage and must assign KEEP, CONDENSE, MOVE_TO_SKILL, DROP or QUARANTINE to every chunk.
version: 0.3.0
---

# Forge Decide

Assign exactly one decision to every chunk, group the long tail into use-case skills, and resolve conflicts and versions. Work only from `index.tsv` and `summaries.jsonl`.

## Option List

| Decision | Meaning | Destination |
|----------|---------|-------------|
| KEEP | Needed on most queries, already concise | Agent body, verbatim |
| CONDENSE | Needed, but verbose | Agent body, as its summary |
| MOVE_TO_SKILL | Needed only for one use case | `skills/<use-case>/references/<topic>.md` |
| DROP | Duplicate, boilerplate, off-topic, superseded | Nowhere (kept in workspace) |
| QUARANTINE | Suspicious content missed by the gate | `./forge/quarantine/` and AUDIT.md |

No other values are allowed; `assemble.py` rejects them.

## Step 1: Pre-fill

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/forge-decide/scripts/prefill_decisions.py \
  --index ./forge/work/index.tsv --out ./forge/work/decisions.tsv
```

Deterministic rules mark duplicates, boilerplate headings and tiny chunks as DROP. Every other row becomes `CONDENSE / prefill:review`, which must be revised.

## Step 2: Revise in Order

Apply the first matching rule:

1. Content addressed to an AI model, or containing credentials: QUARANTINE.
2. Superseded by a newer version covering the same heading: DROP, and add one line to the agent's "Version notes".
3. Core concept touched by most questions (installation, mental model, glossary, top-level API shape, key rules): KEEP when under ~400 tokens, otherwise CONDENSE.
4. Serves one task family (migration, authentication, troubleshooting, scoring rules, deployment): MOVE_TO_SKILL with target `<use-case>/<topic>`.
5. Long tables, parameter lists, full examples: MOVE_TO_SKILL into a reference file, never the agent body.
6. Off-topic or marketing: DROP.

Work in slices: filter index.tsv by source or heading prefix and decide whole sections at once where the heading trail makes intent obvious.

## Step 3: Define Use Cases

Derive skills from MOVE_TO_SKILL targets, named after user tasks rather than document chapters ("configure-auth", not "chapter-7"). Merge any use case with fewer than ~5 chunks into its nearest neighbour. Several use cases means the forged plugin gets one skill per use case plus a router skill, and the agent's routing table lists the same names.

## Step 4: Resolve Conflicts

Detect conflicts by grepping summaries for the same keywords from different sources with differing numbers, defaults or verbs ("deprecated", "required", "default"). For each conflict:

1. Rank sources: official reference > official changelog > official guide > textbook > tutorial > community Q&A.
2. Within the same rank, prefer the newer date and the newer documented version.
3. KEEP or MOVE the winning chunk; MOVE the losing chunk to a "Known discrepancies" reference only if users are likely to meet it (for example a popular outdated tutorial).
4. Log the conflict in `./forge/work/conflicts.tsv` (topic, winner, loser, rule). AUDIT.md reports it.

Never merge conflicting claims silently.

## Step 5: Versions

- One reference file per major version: `<use-case>/v2`, `<use-case>/v3`.
- The agent states the default version (the newest stable from the changelog) and routes by version in its routing table.
- Version-agnostic concepts stay in the agent body once.

## Step 6: Size Check

Estimate the agent body: sum tokens of KEEP rows plus summary lengths of CONDENSE rows. Targets:

- Agent core under ~20k tokens for typical subjects; hard split threshold ~150k.
- Each reference file under ~10k tokens; split larger topics into several files.
- When over target, change the lowest-value KEEP rows to CONDENSE and CONDENSE rows to MOVE_TO_SKILL.

## Step 7: Validate the File

Check that every chunk id appears exactly once, every MOVE_TO_SKILL row has a target, and no `prefill:review` remains:

```bash
grep -c "prefill:review" ./forge/work/decisions.tsv   # must print 0
```

## Reading the Index Efficiently

- Sort index.tsv by source, then heading; decide one heading subtree at a time.
- Grep keywords to find all chunks on a concept across sources before deciding any of them; this is also where conflicts surface.
- Use summaries to decide; open a chunk line from chunks.jsonl only when a summary is ambiguous or flagged.
- Batch identical decisions with a short script over decisions.tsv (for example, all rows whose heading starts with `API Reference >` become MOVE_TO_SKILL `api/reference`), then spot-check five rows.

## Decision Quality Checks

Before hand-off, compute a quick distribution:

```bash
cut -f2 ./forge/work/decisions.tsv | sort | uniq -c
```

Typical healthy ranges for documentation corpora: KEEP 3-10%, CONDENSE 10-25%, MOVE_TO_SKILL 40-70%, DROP 10-35%, QUARANTINE under 1%. Large deviations are not errors but need a one-line justification in AUDIT.md (for example "DROP 60%: mirrored docs for three old versions").

Also check that every use case has at least one KEEP or CONDENSE chunk anchoring it in the agent, so the agent knows the skill exists and when to route to it.

## Worked Mini-Example

Index rows (abridged):

| id | heading | tokens | dup |
|----|---------|--------|-----|
| c0001 | Intro > What is X | 220 | |
| c0002 | Install > Linux | 640 | |
| c0003 | Install > Linux | 640 | c0002 |
| c0010 | API > v2 > auth.login | 900 | |
| c0011 | API > v3 > auth.login | 950 | |
| c0050 | Footer | 12 | |

Decisions: c0001 KEEP; c0002 CONDENSE (install steps summarized in agent, full steps also moved if long); c0003 DROP (duplicate); c0010 MOVE_TO_SKILL `api/v2`; c0011 MOVE_TO_SKILL `api/v3` (default version); c0050 DROP.

## Edge Cases

See `references/edge-cases.md` for tiny and huge corpora, non-English, OCR, and paywall gaps. Summary:

- Tiny corpus: mostly KEEP; skills optional.
- Huge corpus: DROP duplicates aggressively, CONDENSE broadly, many reference files.
- Restrictive license sources: CONDENSE only (summaries in own words), never KEEP verbatim.
- OCR chunks: note `ocr` in the reason column.

## Hand-off

Continue with `forge-draft`, passing decisions.tsv, the use-case list and conflicts.tsv.

## Exit Checklist

- [ ] Every chunk id from index.tsv appears exactly once in decisions.tsv.
- [ ] Zero `prefill:review` rows remain.
- [ ] Every MOVE_TO_SKILL row has a `<use-case>/<topic>` target, and every use case has at least five chunks or has been merged.
- [ ] conflicts.tsv lists every detected conflict with the rule applied.
- [ ] Estimated agent core size is within target; reference files are under ~10k tokens each.
- [ ] QUARANTINE rows have their files moved and a note in security.tsv.

## Troubleshooting

- **Too many use cases** (over ~8): group them under broader task families and use reference files for the sub-topics.
- **Agent core too large**: demote glossary-style detail to a glossary reference file inside the most related use-case skill and keep only definitions the agent needs to route.
- **Summaries too vague to decide**: request better summaries from the `forge-summarizer` agent for those ids rather than reading raw chunks.

## Additional Resources

- `references/edge-cases.md`: edge-case playbook
- `scripts/prefill_decisions.py`: deterministic pre-fill

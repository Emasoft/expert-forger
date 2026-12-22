# Sample Forge Run

Corpus: a folder of markdown docs in `./forge/sources/`. Plugin name: `acme-cli-expert`.

```bash
I=${CLAUDE_PLUGIN_ROOT}/skills/forge-ingest/scripts
G=${CLAUDE_PLUGIN_ROOT}/skills/forge-security-gate/scripts
D=${CLAUDE_PLUGIN_ROOT}/skills/forge-decide/scripts
F=${CLAUDE_PLUGIN_ROOT}/skills/forge-draft/scripts
A=${CLAUDE_PLUGIN_ROOT}/skills/forge-audit/scripts
python3 $I/ingest.py --in ./forge/sources --out ./forge/work/text
python3 $G/sanitize.py --in ./forge/work/text --out ./forge/work/clean --quarantine ./forge/quarantine
python3 $I/chunk.py --in ./forge/work/clean --out ./forge/work/chunks.jsonl --max-tokens 800
python3 $I/index.py --chunks ./forge/work/chunks.jsonl --out ./forge/work/index.tsv
python3 $I/summarize.py --chunks ./forge/work/chunks.jsonl --out ./forge/work/summaries.jsonl
python3 $D/prefill_decisions.py --index ./forge/work/index.tsv --out ./forge/work/decisions.tsv
# revise every prefill:review row (see forge-decide)
python3 $F/assemble.py --decisions ./forge/work/decisions.tsv --chunks ./forge/work/chunks.jsonl \
  --summaries ./forge/work/summaries.jsonl --name acme-cli-expert --out ./forge/out/acme-cli-expert
# rewrite generated placeholder descriptions, then:
python3 $I/token_count.py ./forge/out/acme-cli-expert
python3 $A/validate_plugin.py --strict ./forge/out/acme-cli-expert
python3 $G/secrets_scan.py ./forge/out/acme-cli-expert
python3 $G/run_scanners.py ./forge/out/acme-cli-expert --tsv ./forge/work/security.tsv
python3 $A/grade_rubric.py ./forge/out/acme-cli-expert --out ./forge/work/rubric.json
```

Example `decisions.tsv` rows:

```
c000001	KEEP		core concepts
c000002	CONDENSE		long overview
c000003	MOVE_TO_SKILL	troubleshooting/errors	error catalogue
c000004	DROP		duplicate footer
```

Smoke-test reference (plugin-dev docs as corpus): 43 files ingested, 1723 chunks, heuristic summaries, assembled plugin ~97k tokens.

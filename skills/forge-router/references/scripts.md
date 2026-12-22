# Script Reference

All scripts take `--help`, resolve relative paths against the current directory, and exit non-zero with a message on missing inputs. Prefix each with `python3 ${CLAUDE_PLUGIN_ROOT}/skills/<skill>/scripts/`.

| Skill | Script | Purpose | Key flags | Output / exit |
|-------|--------|---------|-----------|---------------|
| forge-router | forge_status.py | Stage status, loop counter | `--workspace --plugin --bump STAGE --max-loops` | table; exit 3 when loops exceeded |
| forge-search | harvest.py | Record provenance | `add --kind --url --title --date --version --license [--skip-reason]`, `list` | sources.jsonl |
| forge-search | coverage_check.py | Coverage + budget gate | `--db --budget --targets` | exit 0 stop, 1 gaps |
| forge-ingest | ingest.py | Files to text, scanned-PDF flags, OCR | `--in --out [--ocr]` | text/*.txt, ingest_report.json |
| forge-ingest | chunk.py | Heading-aware chunks | `--in --out --max-tokens` | chunks.jsonl |
| forge-ingest | index.py | Compact index + duplicates | `--chunks --out --keywords` | index.tsv |
| forge-ingest | summarize.py | Haiku or heuristic summaries | `--chunks --out [--model] [--lang-note]` | summaries.jsonl |
| forge-ingest | token_count.py | Token counts | `PATH [--json] [--warn]` | exit 2 over limit |
| forge-security-gate | sanitize.py | Hidden chars, injection, malicious code | `--in --out --quarantine [--report-only] [--glob]` | exit 1 on hits |
| forge-security-gate | secrets_scan.py | Secrets/PII | `PATH [--json] [--no-pii] [--allow RE]` | exit 1 on findings |
| forge-security-gate | run_scanners.py | Cisco / Snyk / NVIDIA scanners if installed | `TARGET --tsv` | security.tsv; UNAVAILABLE rows |
| forge-decide | prefill_decisions.py | Deterministic DROP rules + review rows | `--index --out [--force]` | decisions.tsv |
| forge-draft | assemble.py | Plugin skeleton from decisions | `--decisions --chunks --summaries --name --out [--description]` | plugin tree |
| forge-audit | vendor_fetch.py | Clone/reuse plugin-dev, record commit | `--vendor --repo --subdir` | JSON info |
| forge-audit | validate_plugin.py | plugin-validator + skill-reviewer checks | `ROOT [--strict]` | exit 1 on errors |
| forge-audit | grade_rubric.py | Rubric grade (Haiku or heuristic) | `PLUGIN [--validation-log] [--sources] [--out]` | JSON |
| (hook) | hooks/scripts/guard_exec.py | Block executing downloaded code | stdin hook JSON | deny decision |

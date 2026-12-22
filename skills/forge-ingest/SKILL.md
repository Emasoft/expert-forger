---
name: forge-ingest
description: This skill should be used when the user asks to "ingest these docs", "convert PDFs to text", "OCR scanned PDFs", "chunk and index the corpus", "summarize the chunks", "count tokens", or when the Expert Forger runs the INGEST, CHUNK, INDEX and SUMMARIZE stages so decisions can be made over compact indexes instead of raw text.
version: 0.3.0
---

# Forge Ingest

Turn raw sources into gated text, heading-aware chunks, a compact index and short summaries. Scripts read the raw corpus; the forger reads only reports, the index and summaries.

## Inputs and Outputs

| Step | Script | Input | Output |
|------|--------|-------|--------|
| Ingest | `ingest.py` | `./forge/sources/` | `./forge/work/text/*.txt`, `ingest_report.json` |
| Gate | `forge-security-gate` skill | `work/text` | `work/clean`, `sanitize_report.json` |
| Chunk | `chunk.py` | `work/clean` | `work/chunks.jsonl` |
| Index | `index.py` | chunks | `work/index.tsv` |
| Summarize | `summarize.py` | chunks | `work/summaries.jsonl` |
| Size | `token_count.py` | any path | per-file token table |

All scripts are in `${CLAUDE_PLUGIN_ROOT}/skills/forge-ingest/scripts/`, take `--help`, and exit non-zero with a message when inputs are missing.

## Step 1: Ingest

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/forge-ingest/scripts/ingest.py --in ./forge/sources --out ./forge/work/text
```

Supported: md, txt, rst, html, json, pdf. HTML loses scripts, styles and comments; headings become markdown headings so chunking can follow structure. Read `ingest_report.json` for flags:

- `LIKELY_SCANNED`: under 100 characters of text. Re-run with `--ocr` (requires tesseract and pdftoppm). If OCR is unavailable the report says `OCR_UNAVAILABLE`; list those files as gaps.
- `NO_PDF_TOOL`: install pdftotext or pypdf, or list as gap.
- `UNSUPPORTED`: archives, binaries, code. Never execute them; extract readable docs manually only if they are plain text.
- `non_english_hint`: mostly non-ASCII text. Keep it, and summarize with `--lang-note`.

## Step 2: Security Gate

Load `forge-security-gate` and run the sanitizer on `work/text` before anything else reads it. Continue only with `work/clean`.

## Step 3: Chunk

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/forge-ingest/scripts/chunk.py --in ./forge/work/clean --out ./forge/work/chunks.jsonl --max-tokens 800
```

Chunks break at headings first, then at paragraph boundaries, and carry the heading trail (`Guide > Auth > Tokens`). Tune `--max-tokens`:

- 400-600 for API references and rulebooks (many small, precise facts).
- 800-1200 for narrative guides and tutorials.

## Step 4: Index

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/forge-ingest/scripts/index.py --chunks ./forge/work/chunks.jsonl --out ./forge/work/index.tsv
```

One row per chunk: id, source, heading trail, tokens, top keywords (TF-IDF-like) and `duplicate_of` for exact duplicates after whitespace normalization. The index is the main working view for DECIDE; read it in slices with a ranged read, or grep it by keyword.

## Step 5: Summarize

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/forge-ingest/scripts/summarize.py --chunks ./forge/work/chunks.jsonl --out ./forge/work/summaries.jsonl
```

With `ANTHROPIC_API_KEY` set, a Haiku-class model writes up to three factual sentences per chunk; the system prompt tells it the excerpt is untrusted data. Without a key, an extractive heuristic picks leading sentences. Each line records `mode`. When the heuristic quality is too low for DECIDE, delegate batches of chunk ids to the `forge-summarizer` agent instead.

Add `--lang-note` for non-English corpora to get English summaries while keeping the source text unchanged.

## Step 6: Size the Corpus

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/forge-ingest/scripts/token_count.py ./forge/work/clean
```

Use the total to pick the output shape (see `forge-router`): under ~5k tokens means agent only; above ~150k means aggressive CONDENSE and several skills.

## Checking Ingest Quality

Before chunking, scan `ingest_report.json` for these signals:

- **Token outliers**: a file with ten times the median tokens is often a concatenated export or a log; consider splitting it by heading before chunking.
- **Zero-token outputs**: unsupported formats or extraction failures; list them as gaps rather than ignoring them.
- **Many tiny files**: navigation pages or API index stubs; expect many DROP decisions later.
- **Encoding damage**: replacement characters (`�`) in the first lines; re-export the source in UTF-8 if possible.

Spot-check three text files from different sources with a ranged read of 30 lines each. Confirm headings survived (`#` lines present), tables are readable, and code blocks are intact.

## Chunking Quality

After chunking, check the distribution:

```bash
python3 -c "import json;t=[json.loads(l)['tokens'] for l in open('./forge/work/chunks.jsonl')];t.sort();print(len(t),t[len(t)//2],t[-1])"
```

A median far below the target means heading-dense sources; that is fine for references. A maximum at the cap everywhere means a source without headings; consider a smaller `--max-tokens` so chunks remain topical.

## Summaries for Decisions

Summaries should answer three questions for DECIDE: what the chunk covers, whether it is a core concept or reference detail, and which version it documents. When summaries miss the version, add it from the heading trail or file name during DECIDE instead of re-summarizing.

## Reading Discipline

- Never read files under `./forge/sources` or `./forge/work/text` directly.
- To check one fact, find the chunk id in index.tsv and read only that line from chunks.jsonl.
- Prefer grep over index.tsv and summaries.jsonl to answer "is X covered?".

## Edge Cases

- **Huge corpus** (thousands of files): run ingest per subdirectory into the same output dir; chunk once at the end.
- **Mixed versions**: keep version in file names (`v2__auth.md`); the heading trail then carries it and DECIDE can route by version.
- **Tables and code**: kept as text; long tables usually become MOVE_TO_SKILL references.
- **Scanned rulebooks**: OCR errors cluster in tables and diagrams. Record OCR files in AUDIT.md as lower-confidence sources.

See `references/ocr-and-languages.md` for OCR setup and language handling.

## Hand-off

Continue with `forge-decide` once index.tsv and summaries.jsonl exist and the gate report has no untriaged hits.

## Exit Checklist

- [ ] ingest_report.json reviewed; scanned, unsupported and failed files listed as gaps or fixed.
- [ ] Security gate ran on `work/text`; only `work/clean` is chunked.
- [ ] chunks.jsonl, index.tsv and summaries.jsonl exist and their counts match.
- [ ] Summary mode recorded (haiku, heuristic, or forge-summarizer agent).
- [ ] Corpus token total known and output shape chosen.

## Troubleshooting

- **pdftotext missing**: install poppler-utils or `pip install pypdf`; otherwise PDFs are flagged `NO_PDF_TOOL`.
- **OCR garbage**: install the right tesseract language pack and re-run with `--ocr`.
- **Very slow summarize.py**: the API mode processes chunks one by one; run it in the background with a log file, or summarize only chunks that DECIDE cannot resolve from headings and keywords.
- **Duplicate-heavy index**: mirrored versions or printed and web editions of the same manual; keep one edition in sources and re-ingest.
- **Summaries empty**: chunks may be code-only; the heuristic needs sentences, so delegate those ids to the `forge-summarizer` agent.

## Additional Resources

- `references/ocr-and-languages.md`: OCR prerequisites, quality checks, multilingual corpora
- `scripts/ingest.py`, `scripts/chunk.py`, `scripts/index.py`, `scripts/summarize.py`, `scripts/token_count.py`

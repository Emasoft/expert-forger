# Edge Cases

## Conflicting sources
Keep both claims with citations. Prefer official over community and newer over older. Record each conflict in AUDIT.md under "Conflicts".

## Versioned APIs
Create one reference file per major version (`references/v2.md`, `references/v3.md`). State the default version in the agent and route by version in the routing table.

## Tiny corpus (< 5k tokens)
Put everything in the agent body; skip skills unless use cases are clearly distinct.

## Huge corpus
Index first, then DROP duplicates (index.tsv duplicate-of column), CONDENSE long tails and MOVE_TO_SKILL per use case. Split the agent when it exceeds ~150k tokens.

## Non-English
Keep text in the source language. Add English summaries via summarize.py `--lang-note`. Note the languages in README.md.

## Scanned PDFs
ingest.py flags PDFs with under 100 characters per page. Re-run with `--ocr` (requires tesseract + pdftoppm). If unavailable, list the files as gaps.

## Paywalls, login walls, pirated copies
Never fetch or keep. Record with `harvest.py add --skip-reason`.

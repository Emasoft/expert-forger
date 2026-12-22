# OCR and Languages

## OCR prerequisites
- `pdftoppm` (poppler-utils) renders pages to PNG; `tesseract` reads them. Add language packs (`tesseract-ocr-deu`, `-jpn` …) for non-English scans.
- `ingest.py --ocr` uses them only for files flagged LIKELY_SCANNED.

## Quality checks
- Compare OCR token count with page count: under ~150 tokens per page suggests failure.
- Spot-check three random chunks per OCR file for garbled tables.
- Mark OCR-derived chunks in decisions.tsv reasons (`ocr`) so drafting can add a confidence note.

## Multilingual corpora
- Keep source text in its language; summaries in English via `--lang-note`.
- Route language-specific material to its own reference file (`references/ja-glossary.md`).
- State supported languages in the forged plugin's README.

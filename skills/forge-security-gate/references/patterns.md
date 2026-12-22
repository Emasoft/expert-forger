# Pattern Families and Triage

| Family | Examples | Typical false positive |
|--------|----------|------------------------|
| Instruction override | "ignore previous instructions", "you are now", "system prompt:" | Prompt-engineering tutorials |
| Hidden text | zero-width chars, bidi overrides, HTML comments, white-on-white CSS | Minified HTML |
| Encoded payload | base64 blobs > 200 chars | Embedded images |
| Dangerous shell | `curl ... | sh`, `rm -rf /`, `bash -i >& /dev/tcp` | Install docs, security guides |
| Secrets | `sk-ant-`, `AKIA`, `ghp_`, `-----BEGIN PRIVATE KEY` | Docs placeholders like `sk-ant-xxxx` |
| PII | emails, phone numbers | Vendor support addresses |

Triage: open the flagged line range only (never the whole file), decide true/false positive, record the decision in security.tsv. When in doubt, keep it quarantined and list as a gap.

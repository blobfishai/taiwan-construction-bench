# Taiwan Construction Bench (TCB) — Data Card

- **Scale:** `50` Native Harbor 1.0 Public Taiwan Public-Works Construction Tasks (`427` staged exhibits across PDF, XLSX, TXT, DOCX, PNG) + `450` sealed Private Vault tasks.
- **Structure:** `8` Public-Works Wings × `50` Categories mapped to Taiwan's 10-stage / 118-node government construction lifecycle (`營造廠政府工程流程`) and `12` verified Taiwan statutory & engineering-code pillars.
- **Quality, Grader & Privacy Remediation Applied (Dec 26, 2026 — v4.2.0):**
  - Cross-family blind validation (`category:2`, `answers:2`, `rule:1`, `scope:1`, `images:1` strictly from model families `!= written_by`) passed on `500/500` tasks (`50` Public + `450` Private) with `0` external `gymgate --stages spec` blocks and `2,000/2,000` 4-way controls (`oracle=1.0`, `nop=0.0`, `false_output=0.0`, `privacy_gate` v2 = `0` leaks).
  - Multimodal visual, embedded-media & text redaction applied across all `50` public tasks (`tcb_core/privacy_gate.py` v2 with external HMAC denylist + Apple Vision `zh-Hant` OCR + red/blue PE & corporate seal pixel masking + embedded `.docx`/`.xlsx` raster scrubbing + OOXML `docProps` & Excel `xl/externalLinks` stripping).
  - Sealed `v4.2.0` frontier evaluation rollouts (`200` runs across `50` Public tasks × `4` models under a single pinned `grader_sha256`, `0` crashes, `0` replay mismatches) are recorded in `results.csv` and `tasks/*/rollouts/`.
- **Rights & Governance:** Released by Blobfish AI under signed data-partner rights and owner sign-off, subject to the evaluation-only, no-re-identification, and no-pretraining-ingestion terms in [DATA_LICENSE.md](DATA_LICENSE.md).

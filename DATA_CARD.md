# Taiwan Construction Bench (TCB) — Data Card

- **Scale:** `50` Native Harbor 1.0 Public Taiwan Public-Works Construction Tasks (`427` staged exhibits across PDF, XLSX, TXT, DOCX, PNG) + `450` sealed Private Vault tasks.
- **Structure:** `8` Public-Works Wings × `50` Categories mapped to Taiwan's 10-stage / 118-node government construction lifecycle (`營造廠政府工程流程`) and `12` verified Taiwan statutory & engineering-code pillars.
- **Privacy Remediation Applied (Dec 23–26, 2026 — v4.2.0):**
  - Multimodal visual, embedded-media & text redaction applied across all `50` public tasks (`tcb_core/privacy_gate.py` v2.1 with external HMAC denylist + Apple Vision `zh-Hant` OCR + red/blue PE & corporate seal pixel masking + embedded `.docx`/`.xlsx` raster scrubbing + OOXML `docProps` & Excel `xl/externalLinks` stripping + quarantine/replacement of raw personal scans and customs forms from each task's disjoint shard + subcontractor filename neutralization).
  - Pre-redaction evaluation rollouts (`rollouts/`, `results.csv`) were purged upon remediation; post-redaction citation & strict v4.1.1 verifier parity verified across all `50/50` public tasks (`0` privacy findings).
- **Rights & Governance:** Released by Blobfish AI under signed data-partner rights and owner sign-off, subject to the evaluation-only, no-re-identification, and no-pretraining-ingestion terms in [DATA_LICENSE.md](DATA_LICENSE.md).

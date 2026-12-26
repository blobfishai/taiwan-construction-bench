# Taiwan Construction Bench (TCB) — Native Harbor 1.0 Benchmark Suite

[![Harbor: 1.0 Native](https://img.shields.io/badge/Harbor-1.0_Native-0f766e.svg)](docker/Dockerfile.base)
[![License: MIT (Code)](https://img.shields.io/badge/Code_License-MIT-0f766e.svg)](LICENSE)
[![Data License: Eval Only](https://img.shields.io/badge/Data_License-Evaluation_Only-1e3a5f.svg)](DATA_LICENSE.md)
[![Tasks: 50 Public Harbor](https://img.shields.io/badge/Tasks-50_Public_Harbor-b45309.svg)](estate_catalog_public.json)

**Portal:** https://blobfish.ai/tcb

---

## What Taiwan Construction Bench (TCB) Measures

**Taiwan Construction Bench (TCB)** evaluates whether AI agents can perform engineering, estimating, safety, QA, and contract-administration knowledge work across Taiwan's **10-stage / 118-node government construction lifecycle** (`營造廠政府工程流程`).

All `50` public tasks (`tasks/XD-01-01`..`tasks/XD-50-01`) ship in **Native Harbor 1.0 format** (`task.toml`, `instruction.md`, `build.json`, `environment/`, `solution/`, `tests/`) with a canonical stateful **`TCBDatedWorld`** HTTP/JSON-RPC MCP server (`/usr/local/bin/tool`) and `12` verified Taiwan public-works statutory code modules (`tcb_core/tw_public_works_codes.py`).

> **Privacy Remediation Notice (Dec 23–26, 2026 — v4.2.0):** All `50` public tasks underwent full multimodal text, OOXML, embedded Office media (`word/media/*`, `xl/media/*`), Excel `xl/externalLinks` UNC-path stripping, PDF vector, Apple Vision `zh-Hant` OCR, and red/blue PE/corporate seal visual redaction, plus quarantine/replacement of raw personal scans and customs declarations from each task's disjoint shard (`tcb_core/privacy_gate.py` v2.1: `0` findings with external HMAC denylist) and strict v4.1.1 verifier parity (`50/50` PASS). Released under signed data-partner rights and owner sign-off; see [`DATA_CARD.md`](DATA_CARD.md) and [`DATA_LICENSE.md`](DATA_LICENSE.md).

---

## Quickstart (Harbor 1.0 & Offline Verification)

```bash
git clone https://github.com/blobfishai/taiwan-construction-bench.git
cd taiwan-construction-bench
pip install -e ".[dev]"

# 1. Verify all 50 Harbor tasks, document SHA-256 integrity, and 12 Taiwan statutory codes
python3 verify.py
pytest -q

# 2. Run fail-closed privacy & visual-seal audit gate
python3 tcb_core/privacy_gate.py .

# 3. Build the offline Harbor base image & run an oracle verification container
docker build -t tcb-python:3.12 -f docker/Dockerfile.base .
harbor run -p tasks/XD-14-01 -a oracle
```

## Licensing

- **Code (`tcb_core/`, `scripts/`, `tests/`, `docker/`, `rl_post_training/`):** [MIT License](LICENSE).
- **Benchmark Tasks (`tasks/`, `estate_catalog_public.json`):** [Evaluation-Only Data License](DATA_LICENSE.md).

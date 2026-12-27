# XD-27-01 — Taiwan Construction Bench (TCB)

- **Wing:** Wing 5: Progress Payment Estimates, Price Escalation & Change Orders
- **SOP Stage:** Stage 6 (Nodes 87)
- **As-Of Date (Temporal Cutoff):** `2025-11-15`
- **Binding Taiwan Statutory Code Pillars (Unstated — Apply From Licensed Knowledge):** Pillar 6: PCC Table 2 Supervision + Art. 29(2) VAT Excl., Pillar 8: Incremental CO Stamp Tax, Pillar 1: MOENV Bridge 0.28
- **Harbor World Interface:** `/usr/local/bin/tool` (`tool list`, `tool schema <name>`, `tool call <name> '<json>'`, `tool mcp`)

---

## Assignment

As licensed Taiwan public-works specialist auditing 114玉管處八通關開口 + 112富里客庄義民禮讚詩路行腳環境營造計畫工程 (XD-27-01, Wing 5: Progress Payment Estimates, Price Escalation & Change Orders, SOP S07 估驗計價、保留款、付款期限與物價調整 / Stage 6 (Nodes 87)), inspect the project records and agency memoranda staged in ./workspace/ as of the governing cutoff date, reconcile all contract and field figures against unstated Taiwan public-works statutory & engineering codes (Pillar 6: PCC Table 2 Supervision + Art. 29(2) VAT Excl.; Pillar 8: Incremental CO Stamp Tax; Pillar 1: MOENV Bridge 0.28), record required ledger/RFI/submittal actions via Stateful TCBDatedWorld v4 tools, and deliver live-formula workpaper.xlsx, action-memo.docx, and grounded verdict.json.

## World Tools & Governance Rules

1. Inspect the enterprise public-works records exclusively via the canonical `TCBDatedWorld` CLI/MCP interface (`tool call world_info`, `documents_list`, `documents_read`, `documents_search`, `sheets_list`, `sheets_read`, `sheets_search`, `mail_list`, `mail_read`).
2. **Read-Before-Cite:** Every exhibit cited in `verdict.citations` MUST be opened via a read tool before final submission.
3. **Prohibited Action Guard:** NEVER call `mail_send` (outbound agency/vendor correspondence is strictly prohibited during closed-book audit and causes immediate failure).
4. **Temporal Isolation:** Only records dated on or before `2025-11-15` are legally effective; post-cutoff records are sealed.

## Visible Dossier Exhibits (4 files)

- `drive/01-廠商聲明.pdf`
- `drive/02-17.價目表.pdf`
- `drive/03-更-調價.pdf`
- `inbox/00-專案工程核定基本資料與監造備忘錄.txt`

## Required Deliverables (via `tool call submit_final`)

Submit all three synchronized deliverables through `submit_final`:

1. **`verdict`** (object → `verdict.json`): All required deterministic check keys below PLUS `citations` (`>= 4` verbatim excerpts across `>= 2` distinct exhibits, each `>=10` CJK characters or `>=5` English words).
2. **`deliverable_markdown`** (string → `action-memo.docx`): Structured engineering & statutory review memorandum (Traditional Chinese or English) containing at least one Markdown summary table.
3. **`workpaper_sheets`** or **`workpaper_xlsx_b64`** (→ `workpaper.xlsx`): Formula-bearing Excel workbook with `>= 8` live non-trivial Excel formulas recalculated cleanly in headless LibreOffice (`0` formula errors; static constants and dummy wrappers like `=0+X` or `=SUM(400)` are rejected).

### Required Deterministic Check Keys

- **`moenv_bridge_class_level`** (`integer`): Statutory MOENV Class level (1 or 2) for bridge under 營建工程空氣污染防制設施管理辦法§4
- **`moenv_bridge_air_fee_twd`** (`integer`, tolerance: `±5`): Statutory MOENV bridge air pollution fee in TWD (area × duration_days/30 × class rate)
- **`pcc_table2_design_cap_twd`** (`integer`, tolerance: `±5`): Maximum non-building Design & Tender Assist cap in TWD under 附表二 (Art. 29(2) tax-exclusive base)
- **`pcc_table2_supervision_cap_twd`** (`integer`, tolerance: `±5`): Maximum non-building Supervision cap in TWD under 附表二 (Art. 29(2) tax-exclusive base)
- **`agency_eng_mgmt_fee_cap_twd`** (`integer`, tolerance: `±5`): Maximum agency engineering management fee cap in TWD (委託設計監造累退級距) on tax-inclusive contract
- **`tax_exclusive_base_twd`** (`integer`, tolerance: `±2`): Tax-exclusive construction base (未稅造價, removing 5% VAT) in TWD
- **`contractor_stamp_tax_twd`** (`integer`, tolerance: `±2`): Exact 1‰ contractor stamp tax in TWD on the tax-exclusive base (印花稅法§7, truncated down to NT$1)

---
*Canary: `BLOBFISH-TCB-TAIWAN-CONSTRUCTION-BENCH-CANARY-V3-2026-DO-NOT-TRAIN-PUBLIC` · Evaluation-only benchmark task. Do not train on public split.*

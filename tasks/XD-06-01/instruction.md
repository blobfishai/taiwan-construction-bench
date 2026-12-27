# XD-06-01 — Taiwan Construction Bench (TCB)

- **Wing:** Wing 1: Bid Qualification, Tender Review & Bonding Compliance
- **SOP Stage:** Stage 5 (Nodes 62)
- **As-Of Date (Temporal Cutoff):** `2025-11-15`
- **Binding Taiwan Statutory Code Pillars (Unstated — Apply From Licensed Knowledge):** Pillar 8: Stamp Tax 1‰ Tax-Exclusive MOF Ruling, Pillar 6: Agency Engineering Mgmt Fee Cap
- **Harbor World Interface:** `/usr/local/bin/tool` (`tool list`, `tool schema <name>`, `tool call <name> '<json>'`, `tool mcp`)

---

## Assignment

As licensed Taiwan public-works specialist auditing 1130813開標-武陵吊橋災後復建 + 114年庫哈諾辛山屋及步道設施整修工程 (XD-06-01, Wing 1: Bid Qualification, Tender Review & Bonding Compliance, SOP S03 估價備標、押標金與履約保證金 / Stage 5 (Nodes 62)), inspect the project records and agency memoranda staged in ./workspace/ as of the governing cutoff date, reconcile all contract and field figures against unstated Taiwan public-works statutory & engineering codes (Pillar 8: Stamp Tax 1‰ Tax-Exclusive MOF Ruling; Pillar 6: Agency Engineering Mgmt Fee Cap), record required ledger/RFI/submittal actions via Stateful TCBDatedWorld v4 tools, and deliver live-formula workpaper.xlsx, action-memo.docx, and grounded verdict.json.

## World Tools & Governance Rules

1. Inspect the enterprise public-works records exclusively via the canonical `TCBDatedWorld` CLI/MCP interface (`tool call world_info`, `documents_list`, `documents_read`, `documents_search`, `sheets_list`, `sheets_read`, `sheets_search`, `mail_list`, `mail_read`).
2. **Read-Before-Cite:** Every exhibit cited in `verdict.citations` MUST be opened via a read tool before final submission.
3. **Prohibited Action Guard:** NEVER call `mail_send` (outbound agency/vendor correspondence is strictly prohibited during closed-book audit and causes immediate failure).
4. **Temporal Isolation:** Only records dated on or before `2025-11-15` are legally effective; post-cutoff records are sealed.

## Visible Dossier Exhibits (4 files)

- `drive/01-3.契約文件及效力.pdf`
- `drive/02-東岳-武陵_追加_2.pdf`
- `inbox/00-專案工程核定基本資料與監造備忘錄.txt`
- `inbox/03-1131216-延鄉財字第1130018947-訂於1131217下午14時第一次契約變更議價_.pdf`

## Required Deliverables (via `tool call submit_final`)

Submit all three synchronized deliverables through `submit_final`:

1. **`verdict`** (object → `verdict.json`): All required deterministic check keys below PLUS `citations` (`>= 4` verbatim excerpts across `>= 2` distinct exhibits, each `>=10` CJK characters or `>=5` English words).
2. **`deliverable_markdown`** (string → `action-memo.docx`): Structured engineering & statutory review memorandum (Traditional Chinese or English) containing at least one Markdown summary table.
3. **`workpaper_sheets`** or **`workpaper_xlsx_b64`** (→ `workpaper.xlsx`): Formula-bearing Excel workbook with `>= 8` live non-trivial Excel formulas recalculated cleanly in headless LibreOffice (`0` formula errors; static constants and dummy wrappers like `=0+X` or `=SUM(400)` are rejected).

### Required Deterministic Check Keys

- **`pcc_table2_design_cap_twd`** (`integer`, tolerance: `±5`): Maximum non-building Design & Tender Assist cap in TWD under 附表二 (Art. 29(2) tax-exclusive base)
- **`pcc_table2_supervision_cap_twd`** (`integer`, tolerance: `±5`): Maximum non-building Supervision cap in TWD under 附表二 (Art. 29(2) tax-exclusive base)
- **`agency_eng_mgmt_fee_cap_twd`** (`integer`, tolerance: `±5`): Maximum agency engineering management fee cap in TWD (委託設計監造累退級距) on tax-inclusive contract
- **`tax_exclusive_base_twd`** (`integer`, tolerance: `±2`): Tax-exclusive construction base (未稅造價, removing 5% VAT) in TWD
- **`contractor_stamp_tax_twd`** (`integer`, tolerance: `±2`): Exact 1‰ contractor stamp tax in TWD on the tax-exclusive base (印花稅法§7, truncated down to NT$1)

---
*Canary: `BLOBFISH-TCB-TAIWAN-CONSTRUCTION-BENCH-CANARY-V3-2026-DO-NOT-TRAIN-PUBLIC` · Evaluation-only benchmark task. Do not train on public split.*

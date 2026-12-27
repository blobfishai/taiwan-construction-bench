# XD-38-01 — Taiwan Construction Bench (TCB)

- **Wing:** Wing 6: Material Submittals, Lab Testing & Three-Tier Quality Control
- **SOP Stage:** Stage 6 & 8 (Nodes 78, 83, 105)
- **As-Of Date (Temporal Cutoff):** `2025-11-15`
- **Binding Taiwan Statutory Code Pillars (Unstated — Apply From Licensed Knowledge):** Pillar 5: SWCB Building-Land 30% vs Road/Ditch 20% Bonds, Pillar 8: Tax-Exclusive Stamp Tax
- **Harbor World Interface:** `/usr/local/bin/tool` (`tool list`, `tool schema <name>`, `tool call <name> '<json>'`, `tool mcp`)

---

## Assignment

As licensed Taiwan public-works specialist auditing 已完工 (XD-38-01, Wing 6: Material Submittals, Lab Testing & Three-Tier Quality Control, SOP S05 施工執行與三級品管人員配置 / Stage 6 & 8 (Nodes 78, 83, 105)), inspect the project records and agency memoranda staged in ./workspace/ as of the governing cutoff date, reconcile all contract and field figures against unstated Taiwan public-works statutory & engineering codes (Pillar 5: SWCB Building-Land 30% vs Road/Ditch 20% Bonds; Pillar 8: Tax-Exclusive Stamp Tax), record required ledger/RFI/submittal actions via Stateful TCBDatedWorld v4 tools, and deliver live-formula workpaper.xlsx, action-memo.docx, and grounded verdict.json.

## World Tools & Governance Rules

1. Inspect the enterprise public-works records exclusively via the canonical `TCBDatedWorld` CLI/MCP interface (`tool call world_info`, `documents_list`, `documents_read`, `documents_search`, `sheets_list`, `sheets_read`, `sheets_search`, `mail_list`, `mail_read`).
2. **Read-Before-Cite:** Every exhibit cited in `verdict.citations` MUST be opened via a read tool before final submission.
3. **Prohibited Action Guard:** NEVER call `mail_send` (outbound agency/vendor correspondence is strictly prohibited during closed-book audit and causes immediate failure).
4. **Temporal Isolation:** Only records dated on or before `2025-11-15` are legally effective; post-cutoff records are sealed.

## Visible Dossier Exhibits (4 files)

- `drive/01-1130626-113山風一號吊橋邊坡整修-監測工程估價單.pdf`
- `drive/02-張淑芬品管費.pdf`
- `drive/03-傾斜管-完工切結書_表APB-02_1.docx`
- `inbox/00-專案工程核定基本資料與監造備忘錄.txt`

## Required Deliverables (via `tool call submit_final`)

Submit all three synchronized deliverables through `submit_final`:

1. **`verdict`** (object → `verdict.json`): All required deterministic check keys below PLUS `citations` (`>= 4` verbatim excerpts across `>= 2` distinct exhibits, each `>=10` CJK characters or `>=5` English words).
2. **`deliverable_markdown`** (string → `action-memo.docx`): Structured engineering & statutory review memorandum (Traditional Chinese or English) containing at least one Markdown summary table.
3. **`workpaper_sheets`** or **`workpaper_xlsx_b64`** (→ `workpaper.xlsx`): Formula-bearing Excel workbook with `>= 8` live non-trivial Excel formulas recalculated cleanly in headless LibreOffice (`0` formula errors; static constants and dummy wrappers like `=0+X` or `=SUM(400)` are rejected).

### Required Deterministic Check Keys

- **`swcb_statutory_bond_twd`** (`integer`): Statutory SWCB bond in TWD under 水土保持保證金辦法§2 on the tax-exclusive SWC engineering cost, truncated down to whole NT$10,000
- **`tax_exclusive_base_twd`** (`integer`, tolerance: `±2`): Tax-exclusive construction base (未稅造價, removing 5% VAT) in TWD
- **`contractor_stamp_tax_twd`** (`integer`, tolerance: `±2`): Exact 1‰ contractor stamp tax in TWD on the tax-exclusive base (印花稅法§7, truncated down to NT$1)

---
*Canary: `BLOBFISH-TCB-TAIWAN-CONSTRUCTION-BENCH-CANARY-V3-2026-DO-NOT-TRAIN-PUBLIC` · Evaluation-only benchmark task. Do not train on public split.*

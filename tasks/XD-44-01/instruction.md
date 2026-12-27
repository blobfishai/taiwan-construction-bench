# XD-44-01 — Taiwan Construction Bench (TCB)

- **Wing:** Wing 8: Multimodal Site Verification, Drone Surveys, Acceptance & Warranty Closeout
- **SOP Stage:** Stage 6-7 (Nodes 87, 92-94)
- **As-Of Date (Temporal Cutoff):** `2025-11-15`
- **Binding Taiwan Statutory Code Pillars (Unstated — Apply From Licensed Knowledge):** Pillar 1: MOENV Bridge/Road/Other Air Fee Rates, Pillar 5: SWCB Slope Bond Ratios
- **Harbor World Interface:** `/usr/local/bin/tool` (`tool list`, `tool schema <name>`, `tool call <name> '<json>'`, `tool mcp`)

---

## Assignment

As licensed Taiwan public-works specialist auditing 05_現場勘查與空拍影片/1110919登山友提供”抱崖-瓦拉米-登山口”步道路況 (XD-44-01, Wing 8: Multimodal Site Verification, Drone Surveys, Acceptance & Warranty Closeout, SOP S08 異議、申訴與履約爭議處理時效 / Stage 6-7 (Nodes 87, 92-94)), inspect the project records and agency memoranda staged in ./workspace/ as of the governing cutoff date, reconcile all contract and field figures against unstated Taiwan public-works statutory & engineering codes (Pillar 1: MOENV Bridge/Road/Other Air Fee Rates; Pillar 5: SWCB Slope Bond Ratios), record required ledger/RFI/submittal actions via Stateful TCBDatedWorld v4 tools, and deliver live-formula workpaper.xlsx, action-memo.docx, and grounded verdict.json.

## World Tools & Governance Rules

1. Inspect the enterprise public-works records exclusively via the canonical `TCBDatedWorld` CLI/MCP interface (`tool call world_info`, `documents_list`, `documents_read`, `documents_search`, `sheets_list`, `sheets_read`, `sheets_search`, `mail_list`, `mail_read`).
2. **Read-Before-Cite:** Every exhibit cited in `verdict.citations` MUST be opened via a read tool before final submission.
3. **Prohibited Action Guard:** NEVER call `mail_send` (outbound agency/vendor correspondence is strictly prohibited during closed-book audit and causes immediate failure).
4. **Temporal Isolation:** Only records dated on or before `2025-11-15` are legally effective; post-cutoff records are sealed.

## Visible Dossier Exhibits (4 files)

- `drive/01-1663735951159.png`
- `drive/02-1663735938546.png`
- `drive/03-1663735924674.png`
- `inbox/00-專案工程核定基本資料與監造備忘錄.txt`

## Required Deliverables (via `tool call submit_final`)

Submit all three synchronized deliverables through `submit_final`:

1. **`verdict`** (object → `verdict.json`): All required deterministic check keys below PLUS `citations` (`>= 4` verbatim excerpts across `>= 1` distinct exhibits, each `>=10` CJK characters or `>=5` English words).
2. **`deliverable_markdown`** (string → `action-memo.docx`): Structured engineering & statutory review memorandum (Traditional Chinese or English) containing at least one Markdown summary table.
3. **`workpaper_sheets`** or **`workpaper_xlsx_b64`** (→ `workpaper.xlsx`): Formula-bearing Excel workbook with `>= 8` live non-trivial Excel formulas recalculated cleanly in headless LibreOffice (`0` formula errors; static constants and dummy wrappers like `=0+X` or `=SUM(400)` are rejected).

### Required Deterministic Check Keys

- **`moenv_bridge_class_level`** (`integer`): Statutory MOENV Class level (1 or 2) for bridge under 營建工程空氣污染防制設施管理辦法§4
- **`moenv_bridge_air_fee_twd`** (`integer`, tolerance: `±5`): Statutory MOENV bridge air pollution fee in TWD (area × duration_days/30 × class rate)
- **`swcb_statutory_bond_twd`** (`integer`): Statutory SWCB bond in TWD under 水土保持保證金辦法§2 on the tax-exclusive SWC engineering cost, truncated down to whole NT$10,000

---
*Canary: `BLOBFISH-TCB-TAIWAN-CONSTRUCTION-BENCH-CANARY-V3-2026-DO-NOT-TRAIN-PUBLIC` · Evaluation-only benchmark task. Do not train on public split.*

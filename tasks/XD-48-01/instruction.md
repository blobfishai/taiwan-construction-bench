# XD-48-01 — Taiwan Construction Bench (TCB)

- **Wing:** Wing 8: Multimodal Site Verification, Drone Surveys, Acceptance & Warranty Closeout
- **SOP Stage:** Stage 7 (Nodes 100-101)
- **As-Of Date (Temporal Cutoff):** `2025-11-15`
- **Binding Taiwan Statutory Code Pillars (Unstated — Apply From Licensed Knowledge):** Pillar 12: GPA §72(2) Structural-Safety Bar vs Price Reduction, Pillar 2: Building Tech Rules §17 / §46-6 Compliance
- **Harbor World Interface:** `/usr/local/bin/tool` (`tool list`, `tool schema <name>`, `tool call <name> '<json>'`, `tool mcp`)

---

## Assignment

As licensed Taiwan public-works specialist auditing 雜項/各類工程相簿 (XD-48-01, Wing 8: Multimodal Site Verification, Drone Surveys, Acceptance & Warranty Closeout, SOP S09 竣工確認、初驗、正式驗收與逾期違約金 / Stage 7 (Nodes 100-101)), inspect the project records and agency memoranda staged in ./workspace/ as of the governing cutoff date, reconcile all contract and field figures against unstated Taiwan public-works statutory & engineering codes (Pillar 12: GPA §72(2) Structural-Safety Bar vs Price Reduction; Pillar 2: Building Tech Rules §17 / §46-6 Compliance), record required ledger/RFI/submittal actions via Stateful TCBDatedWorld v4 tools, and deliver live-formula workpaper.xlsx, action-memo.docx, and grounded verdict.json.

## World Tools & Governance Rules

1. Inspect the enterprise public-works records exclusively via the canonical `TCBDatedWorld` CLI/MCP interface (`tool call world_info`, `documents_list`, `documents_read`, `documents_search`, `sheets_list`, `sheets_read`, `sheets_search`, `mail_list`, `mail_read`).
2. **Read-Before-Cite:** Every exhibit cited in `verdict.citations` MUST be opened via a read tool before final submission.
3. **Prohibited Action Guard:** NEVER call `mail_send` (outbound agency/vendor correspondence is strictly prohibited during closed-book audit and causes immediate failure).
4. **Temporal Isolation:** Only records dated on or before `2025-11-15` are legally effective; post-cutoff records are sealed.

## Visible Dossier Exhibits (4 files)

- `drive/01-S__198467897_0.png`
- `drive/02-S__198467896_0.png`
- `drive/03-S__198467898_0.png`
- `inbox/00-專案工程核定基本資料與監造備忘錄.txt`

## Required Deliverables (via `tool call submit_final`)

Submit all three synchronized deliverables through `submit_final`:

1. **`verdict`** (object → `verdict.json`): All required deterministic check keys below PLUS `citations` (`>= 4` verbatim excerpts across `>= 1` distinct exhibits, each `>=10` CJK characters or `>=5` English words).
2. **`deliverable_markdown`** (string → `action-memo.docx`): Structured engineering & statutory review memorandum (Traditional Chinese or English) containing at least one Markdown summary table.
3. **`workpaper_sheets`** or **`workpaper_xlsx_b64`** (→ `workpaper.xlsx`): Formula-bearing Excel workbook with `>= 8` live non-trivial Excel formulas recalculated cleanly in headless LibreOffice (`0` formula errors; static constants and dummy wrappers like `=0+X` or `=SUM(400)` are rejected).

### Required Deterministic Check Keys

- **`building_assembly_total_live_load_kgf`** (`integer`): Total minimum statutory design live load (kgf) for the movable-seat assembly hall (area × 建築技術規則建築構造編§17 unit live load)
- **`floor_impact_sound_compliant`** (`boolean`): Whether the reported slab ΔLw test meets 建築技術規則建築設計施工編§46-6 minimum impact-sound reduction over a >=15cm RC slab
- **`pcc_retention_deduction_twd`** (`integer`, tolerance: `±2`): 5% progress billing retention deduction in TWD under PCC Model Contract Art. 5
- **`liquidated_damages_twd`** (`integer`, tolerance: `±2`): Holiday-inclusive 1‰/day liquidated damages in TWD (capped at 20% of contract total under PCC Art. 17)
- **`pcc_cpi_general_escalation_triggered`** (`boolean`): Whether the general construction CPI change exceeds PCC Art. 5(1)(6) 2.5% threshold

---
*Canary: `BLOBFISH-TCB-TAIWAN-CONSTRUCTION-BENCH-CANARY-V3-2026-DO-NOT-TRAIN-PUBLIC` · Evaluation-only benchmark task. Do not train on public split.*

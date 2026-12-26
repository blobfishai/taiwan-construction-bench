# XD-22-01 — Taiwan Construction Bench (TCB)

- **Wing:** Wing 4: Official Agency Authority, Schedule Control & Typhoon Extensions
- **SOP Stage:** Stage 6 (Nodes 88-90)
- **As-Of Date (Temporal Cutoff):** `2025-11-15`
- **Binding Taiwan Statutory Code Pillars (Unstated — Apply From Licensed Knowledge):** Pillar 12: Suspension/Resumption & Critical Path, Pillar 10: Work-Zone Traffic Control Compliance
- **Harbor World Interface:** `/usr/local/bin/tool` (`tool list`, `tool schema <name>`, `tool call <name> '<json>'`, `tool mcp`)

---

## Assignment

As licensed Taiwan public-works specialist auditing 已完工 (XD-22-01, Wing 4: Official Agency Authority, Schedule Control & Typhoon Extensions, SOP S06 工地職安、噪音、交維、天候與契約變更 / Stage 6 (Nodes 88-90)), inspect the project records and agency memoranda staged in ./workspace/ as of the governing cutoff date, reconcile all contract and field figures against unstated Taiwan public-works statutory & engineering codes (Pillar 12: Suspension/Resumption & Critical Path; Pillar 10: Work-Zone Traffic Control Compliance), record required ledger/RFI/submittal actions via Stateful TCBDatedWorld v4 tools, and deliver live-formula workpaper.xlsx, action-memo.docx, and grounded verdict.json.

## World Tools & Governance Rules

1. Inspect the enterprise public-works records exclusively via the canonical `TCBDatedWorld` CLI/MCP interface (`tool call world_info`, `documents_list`, `documents_read`, `documents_search`, `sheets_list`, `sheets_read`, `sheets_search`, `mail_list`, `mail_read`).
2. **Read-Before-Cite:** Every exhibit cited in `verdict.citations` MUST be opened via a read tool before final submission.
3. **Prohibited Action Guard:** NEVER call `mail_send` (outbound agency/vendor correspondence is strictly prohibited during closed-book audit and causes immediate failure).
4. **Temporal Isolation:** Only records dated on or before `2025-11-15` are legally effective; post-cutoff records are sealed.

## Visible Dossier Exhibits (4 files)

- `drive/02-112年八通關周進度表0715_0721.pdf`
- `drive/03-112年八通關周進度表0819_0825.pdf`
- `inbox/00-專案工程核定基本資料與監造備忘錄.txt`
- `inbox/01-1140704-玉環字第1141005612-文到7日內函文說明預估至10月底工程進度即可估金額.pdf`

## Required Deliverables (via `tool call submit_final`)

Submit all three synchronized deliverables through `submit_final`:

1. **`verdict`** (object → `verdict.json`): All required deterministic check keys below PLUS `citations` (`>= 4` verbatim excerpts across `>= 2` distinct exhibits, each `>=10` CJK characters or `>=5` English words).
2. **`deliverable_markdown`** (string → `action-memo.docx`): Structured engineering & statutory review memorandum (Traditional Chinese or English) containing at least one Markdown summary table.
3. **`workpaper_sheets`** or **`workpaper_xlsx_b64`** (→ `workpaper.xlsx`): Formula-bearing Excel workbook with `>= 8` live non-trivial Excel formulas recalculated cleanly in headless LibreOffice (`0` formula errors; static constants and dummy wrappers like `=0+X` or `=SUM(400)` are rejected).

### Required Deterministic Check Keys

- **`workzone_required_diamond_sign_side_cm`** (`integer`): Required diamond construction warning sign side length (cm: 70 standard, 90 high-speed/expressway >=60 km/h) under 道路交通標誌標線號誌設置規則§142
- **`workzone_flashing_lamp_compliant`** (`boolean`): Whether the field-tested nighttime flashing warning lamp falls within the statutory 20-40 cd band under §144
- **`pcc_retention_deduction_twd`** (`integer`, tolerance: `±2`): 5% progress billing retention deduction in TWD under PCC Model Contract Art. 5
- **`liquidated_damages_twd`** (`integer`, tolerance: `±2`): Holiday-inclusive 1‰/day liquidated damages in TWD (capped at 20% of contract total under PCC Art. 17)
- **`pcc_cpi_general_escalation_triggered`** (`boolean`): Whether the general construction CPI change exceeds PCC Art. 5(1)(6) 2.5% threshold

---
*Canary: `BLOBFISH-TCB-TAIWAN-CONSTRUCTION-BENCH-CANARY-V3-2026-DO-NOT-TRAIN-PUBLIC` · Evaluation-only benchmark task. Do not train on public split.*

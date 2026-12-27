# XD-11-01 — Taiwan Construction Bench (TCB)

- **Wing:** Wing 2: BOQ Pricing, Unit-Price Analysis & Subcontractor Procurement
- **SOP Stage:** Stage 3 (Nodes 36)
- **As-Of Date (Temporal Cutoff):** `2025-11-15`
- **Binding Taiwan Statutory Code Pillars (Unstated — Apply From Licensed Knowledge):** Pillar 4: Taiwan OSHA Temporary Works / Crane 10 m/s, Pillar 10: Work-Zone Traffic Control Specs
- **Harbor World Interface:** `/usr/local/bin/tool` (`tool list`, `tool schema <name>`, `tool call <name> '<json>'`, `tool mcp`)

---

## Assignment

As licensed Taiwan public-works specialist auditing 已完工 (XD-11-01, Wing 2: BOQ Pricing, Unit-Price Analysis & Subcontractor Procurement, SOP S02 開標、減價比減與超底價決標 / Stage 3 (Nodes 36)), inspect the project records and agency memoranda staged in ./workspace/ as of the governing cutoff date, reconcile all contract and field figures against unstated Taiwan public-works statutory & engineering codes (Pillar 4: Taiwan OSHA Temporary Works / Crane 10 m/s; Pillar 10: Work-Zone Traffic Control Specs), record required ledger/RFI/submittal actions via Stateful TCBDatedWorld v4 tools, and deliver live-formula workpaper.xlsx, action-memo.docx, and grounded verdict.json.

## World Tools & Governance Rules

1. Inspect the enterprise public-works records exclusively via the canonical `TCBDatedWorld` CLI/MCP interface (`tool call world_info`, `documents_list`, `documents_read`, `documents_search`, `sheets_list`, `sheets_read`, `sheets_search`, `mail_list`, `mail_read`).
2. **Read-Before-Cite:** Every exhibit cited in `verdict.citations` MUST be opened via a read tool before final submission.
3. **Prohibited Action Guard:** NEVER call `mail_send` (outbound agency/vendor correspondence is strictly prohibited during closed-book audit and causes immediate failure).
4. **Temporal Isolation:** Only records dated on or before `2025-11-15` are legally effective; post-cutoff records are sealed.

## Visible Dossier Exhibits (4 files)

- `drive/01-LINE_ALBUM_115313_西側地梁基礎模板組立及混凝土澆置_260518_3.png`
- `drive/02-LINE_ALBUM_115313_西側地梁基礎模板組立及混凝土澆置_260518_2.png`
- `drive/03-LINE_ALBUM_115313_西側地梁基礎模板組立及混凝土澆置_260518_1.png`
- `inbox/00-專案工程核定基本資料與監造備忘錄.txt`

## Required Deliverables (via `tool call submit_final`)

Submit all three synchronized deliverables through `submit_final`:

1. **`verdict`** (object → `verdict.json`): All required deterministic check keys below PLUS `citations` (`>= 4` verbatim excerpts across `>= 1` distinct exhibits, each `>=10` CJK characters or `>=5` English words).
2. **`deliverable_markdown`** (string → `action-memo.docx`): Structured engineering & statutory review memorandum (Traditional Chinese or English) containing at least one Markdown summary table.
3. **`workpaper_sheets`** or **`workpaper_xlsx_b64`** (→ `workpaper.xlsx`): Formula-bearing Excel workbook with `>= 8` live non-trivial Excel formulas recalculated cleanly in headless LibreOffice (`0` formula errors; static constants and dummy wrappers like `=0+X` or `=SUM(400)` are rejected).

### Required Deterministic Check Keys

- **`osha_fulltime_level1_unit_required`** (`boolean`): Whether 職業安全衛生管理辦法§2-1 requires a dedicated full-time Level-1 safety unit for the combined prime+sub site headcount
- **`osha_required_specialists_count`** (`integer`): Minimum licensed 職業安全衛生管理員 count under 附表二 for construction (第一類事業)
- **`wbgt_rest_protocol_triggered`** (`boolean`): Whether the recorded outdoor WBGT exceeds Taiwan 高溫作業勞工作息時間標準§5 continuous-work limit
- **`workzone_required_diamond_sign_side_cm`** (`integer`): Required diamond construction warning sign side length (cm: 70 standard, 90 high-speed/expressway >=60 km/h) under 道路交通標誌標線號誌設置規則§142
- **`workzone_flashing_lamp_compliant`** (`boolean`): Whether the field-tested nighttime flashing warning lamp falls within the statutory 20-40 cd band under §144

---
*Canary: `BLOBFISH-TCB-TAIWAN-CONSTRUCTION-BENCH-CANARY-V3-2026-DO-NOT-TRAIN-PUBLIC` · Evaluation-only benchmark task. Do not train on public split.*

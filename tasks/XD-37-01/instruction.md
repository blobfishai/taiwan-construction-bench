# XD-37-01 — Taiwan Construction Bench (TCB)

- **Wing:** Wing 6: Material Submittals, Lab Testing & Three-Tier Quality Control
- **SOP Stage:** Stage 5 (Nodes 66-68, 74)
- **As-Of Date (Temporal Cutoff):** `2025-11-15`
- **Binding Taiwan Statutory Code Pillars (Unstated — Apply From Licensed Knowledge):** Pillar 10: Work-Zone Sign 70/90cm & Lamp 20-40 cd, Pillar 11: Zone 1-4 Construction Noise Limits
- **Harbor World Interface:** `/usr/local/bin/tool` (`tool list`, `tool schema <name>`, `tool call <name> '<json>'`, `tool mcp`)

---

## Assignment

As licensed Taiwan public-works specialist auditing 1131008廣原國小營造原住民族文化學習場域計畫 (XD-37-01, Wing 6: Material Submittals, Lab Testing & Three-Tier Quality Control, SOP S05 施工執行與三級品管人員配置 / Stage 5 (Nodes 66-68, 74)), inspect the project records and agency memoranda staged in ./workspace/ as of the governing cutoff date, reconcile all contract and field figures against unstated Taiwan public-works statutory & engineering codes (Pillar 10: Work-Zone Sign 70/90cm & Lamp 20-40 cd; Pillar 11: Zone 1-4 Construction Noise Limits), record required ledger/RFI/submittal actions via Stateful TCBDatedWorld v4 tools, and deliver live-formula workpaper.xlsx, action-memo.docx, and grounded verdict.json.

## World Tools & Governance Rules

1. Inspect the enterprise public-works records exclusively via the canonical `TCBDatedWorld` CLI/MCP interface (`tool call world_info`, `documents_list`, `documents_read`, `documents_search`, `sheets_list`, `sheets_read`, `sheets_search`, `mail_list`, `mail_read`).
2. **Read-Before-Cite:** Every exhibit cited in `verdict.citations` MUST be opened via a read tool before final submission.
3. **Prohibited Action Guard:** NEVER call `mail_send` (outbound agency/vendor correspondence is strictly prohibited during closed-book audit and causes immediate failure).
4. **Temporal Isolation:** Only records dated on or before `2025-11-15` are legally effective; post-cutoff records are sealed.

## Visible Dossier Exhibits (4 files)

- `drive/01-廣原國小-品質與施工計畫書2.pdf`
- `drive/02-告示牌.pdf`
- `drive/03-廣原國小-品質與施工計畫書2.docx`
- `inbox/00-專案工程核定基本資料與監造備忘錄.txt`

## Required Deliverables (via `tool call submit_final`)

Submit all three synchronized deliverables through `submit_final`:

1. **`verdict`** (object → `verdict.json`): All required deterministic check keys below PLUS `citations` (`>= 4` verbatim excerpts across `>= 2` distinct exhibits, each `>=10` CJK characters or `>=5` English words).
2. **`deliverable_markdown`** (string → `action-memo.docx`): Structured engineering & statutory review memorandum (Traditional Chinese or English) containing at least one Markdown summary table.
3. **`workpaper_sheets`** or **`workpaper_xlsx_b64`** (→ `workpaper.xlsx`): Formula-bearing Excel workbook with `>= 8` live non-trivial Excel formulas recalculated cleanly in headless LibreOffice (`0` formula errors; static constants and dummy wrappers like `=0+X` or `=SUM(400)` are rejected).

### Required Deterministic Check Keys

- **`workzone_required_diamond_sign_side_cm`** (`integer`): Required diamond construction warning sign side length (cm: 70 standard, 90 high-speed/expressway >=60 km/h) under 道路交通標誌標線號誌設置規則§142
- **`workzone_flashing_lamp_compliant`** (`boolean`): Whether the field-tested nighttime flashing warning lamp falls within the statutory 20-40 cd band under §144
- **`noise_zone_evening_leq_db`** (`integer`): Statutory evening (19:00-22:00) construction Leq limit in dB(A) for the governing Noise Control Zone under 噪音管制標準§6
- **`noise_zone_night_lmax_db`** (`integer`): Statutory nighttime construction Lmax limit in dB(A) for the governing Noise Control Zone under 噪音管制標準§6 (Class 1-2: 70 dB; Class 3-4: 75 dB)

---
*Canary: `BLOBFISH-TCB-TAIWAN-CONSTRUCTION-BENCH-CANARY-V3-2026-DO-NOT-TRAIN-PUBLIC` · Evaluation-only benchmark task. Do not train on public split.*

# XD-18-01 — Taiwan Construction Bench (TCB)

- **Wing:** Wing 3: Multimodal CAD / Engineering Drawing Takeoff & Code Compliance
- **SOP Stage:** Stage 2-3 & 5 (Nodes 27, 68)
- **As-Of Date (Temporal Cutoff):** `2025-11-15`
- **Binding Taiwan Statutory Code Pillars (Unstated — Apply From Licensed Knowledge):** Pillar 2: Building Tech Rules §46-6 Acoustics (17/58 dB), Pillar 10: Traffic Sign 70/90cm & Lamp 20-40 cd
- **Harbor World Interface:** `/usr/local/bin/tool` (`tool list`, `tool schema <name>`, `tool call <name> '<json>'`, `tool mcp`)

---

## Assignment

As licensed Taiwan public-works specialist auditing 114玉管處八通關開口 + 114年庫哈諾辛山屋及步道設施整修工程 (XD-18-01, Wing 3: Multimodal CAD / Engineering Drawing Takeoff & Code Compliance, SOP S04 開工前人員報備、保險與環保水保許可 / Stage 2-3 & 5 (Nodes 27, 68)), inspect the project records and agency memoranda staged in ./workspace/ as of the governing cutoff date, reconcile all contract and field figures against unstated Taiwan public-works statutory & engineering codes (Pillar 2: Building Tech Rules §46-6 Acoustics (17/58 dB); Pillar 10: Traffic Sign 70/90cm & Lamp 20-40 cd), record required ledger/RFI/submittal actions via Stateful TCBDatedWorld v4 tools, and deliver live-formula workpaper.xlsx, action-memo.docx, and grounded verdict.json.

## World Tools & Governance Rules

1. Inspect the enterprise public-works records exclusively via the canonical `TCBDatedWorld` CLI/MCP interface (`tool call world_info`, `documents_list`, `documents_read`, `documents_search`, `sheets_list`, `sheets_read`, `sheets_search`, `mail_list`, `mail_read`).
2. **Read-Before-Cite:** Every exhibit cited in `verdict.citations` MUST be opened via a read tool before final submission.
3. **Prohibited Action Guard:** NEVER call `mail_send` (outbound agency/vendor correspondence is strictly prohibited during closed-book audit and causes immediate failure).
4. **Temporal Isolation:** Only records dated on or before `2025-11-15` are legally effective; post-cutoff records are sealed.

## Visible Dossier Exhibits (4 files)

- `drive/01-03-圖說_廣原國小-113年營造原住民族文化學習場域計畫案_阿布傳統家屋工程_組合修正後113.pdf`
- `drive/02-8-圖說_廣原國小印.pdf`
- `drive/03-06.1120124-設計圖-卓溪鄉古風村崙天秀巒射耳場周邊設施改善工程.pdf`
- `inbox/00-專案工程核定基本資料與監造備忘錄.txt`

## Required Deliverables (via `tool call submit_final`)

Submit all three synchronized deliverables through `submit_final`:

1. **`verdict`** (object → `verdict.json`): All required deterministic check keys below PLUS `citations` (`>= 4` verbatim excerpts across `>= 2` distinct exhibits, each `>=10` CJK characters or `>=5` English words).
2. **`deliverable_markdown`** (string → `action-memo.docx`): Structured engineering & statutory review memorandum (Traditional Chinese or English) containing at least one Markdown summary table.
3. **`workpaper_sheets`** or **`workpaper_xlsx_b64`** (→ `workpaper.xlsx`): Formula-bearing Excel workbook with `>= 8` live non-trivial Excel formulas recalculated cleanly in headless LibreOffice (`0` formula errors; static constants and dummy wrappers like `=0+X` or `=SUM(400)` are rejected).

### Required Deterministic Check Keys

- **`building_assembly_total_live_load_kgf`** (`integer`): Total minimum statutory design live load (kgf) for the movable-seat assembly hall (area × 建築技術規則建築構造編§17 unit live load)
- **`floor_impact_sound_compliant`** (`boolean`): Whether the reported slab ΔLw test meets 建築技術規則建築設計施工編§46-6 minimum impact-sound reduction over a >=15cm RC slab
- **`workzone_required_diamond_sign_side_cm`** (`integer`): Required diamond construction warning sign side length (cm: 70 standard, 90 high-speed/expressway >=60 km/h) under 道路交通標誌標線號誌設置規則§142
- **`workzone_flashing_lamp_compliant`** (`boolean`): Whether the field-tested nighttime flashing warning lamp falls within the statutory 20-40 cd band under §144

---
*Canary: `BLOBFISH-TCB-TAIWAN-CONSTRUCTION-BENCH-CANARY-V3-2026-DO-NOT-TRAIN-PUBLIC` · Evaluation-only benchmark task. Do not train on public split.*

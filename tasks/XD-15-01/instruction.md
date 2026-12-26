# XD-15-01 — Taiwan Construction Bench (TCB)

- **Wing:** Wing 3: Multimodal CAD / Engineering Drawing Takeoff & Code Compliance
- **SOP Stage:** Stage 2-3 (Nodes 27, 32)
- **As-Of Date (Temporal Cutoff):** `2025-11-15`
- **Binding Taiwan Statutory Code Pillars (Unstated — Apply From Licensed Knowledge):** Pillar 2: Building Tech Rules §17 Structural Loads, Pillar 7: §18(4) 25m Bridge Span Superintendent Trigger
- **Harbor World Interface:** `/usr/local/bin/tool` (`tool list`, `tool schema <name>`, `tool call <name> '<json>'`, `tool mcp`)

---

## Assignment

As licensed Taiwan public-works specialist auditing 1130813開標-武陵吊橋災後復建 + 已完工 (XD-15-01, Wing 3: Multimodal CAD / Engineering Drawing Takeoff & Code Compliance, SOP S04 開工前人員報備、保險與環保水保許可 / Stage 2-3 (Nodes 27, 32)), inspect the project records and agency memoranda staged in ./workspace/ as of the governing cutoff date, reconcile all contract and field figures against unstated Taiwan public-works statutory & engineering codes (Pillar 2: Building Tech Rules §17 Structural Loads; Pillar 7: §18(4) 25m Bridge Span Superintendent Trigger), record required ledger/RFI/submittal actions via Stateful TCBDatedWorld v4 tools, and deliver live-formula workpaper.xlsx, action-memo.docx, and grounded verdict.json.

## World Tools & Governance Rules

1. Inspect the enterprise public-works records exclusively via the canonical `TCBDatedWorld` CLI/MCP interface (`tool call world_info`, `documents_list`, `documents_read`, `documents_search`, `sheets_list`, `sheets_read`, `sheets_search`, `mail_list`, `mail_read`).
2. **Read-Before-Cite:** Every exhibit cited in `verdict.citations` MUST be opened via a read tool before final submission.
3. **Prohibited Action Guard:** NEVER call `mail_send` (outbound agency/vendor correspondence is strictly prohibited during closed-book audit and causes immediate failure).
4. **Temporal Isolation:** Only records dated on or before `2025-11-15` are legally effective; post-cutoff records are sealed.

## Visible Dossier Exhibits (4 files)

- `drive/01-7.113年0403地震武陵吊橋災後復建工程-圖說.pdf`
- `drive/02-08_圖說_羅山瀑布拱橋修繕工程.pdf`
- `drive/03-37工程設計圖說_吊橋.pdf`
- `inbox/00-專案工程核定基本資料與監造備忘錄.txt`

## Required Deliverables (via `tool call submit_final`)

Submit all three synchronized deliverables through `submit_final`:

1. **`verdict`** (object → `verdict.json`): All required deterministic check keys below PLUS `citations` (`>= 4` verbatim excerpts across `>= 2` distinct exhibits, each `>=10` CJK characters or `>=5` English words).
2. **`deliverable_markdown`** (string → `action-memo.docx`): Structured engineering & statutory review memorandum (Traditional Chinese or English) containing at least one Markdown summary table.
3. **`workpaper_sheets`** or **`workpaper_xlsx_b64`** (→ `workpaper.xlsx`): Formula-bearing Excel workbook with `>= 8` live non-trivial Excel formulas recalculated cleanly in headless LibreOffice (`0` formula errors; static constants and dummy wrappers like `=0+X` or `=SUM(400)` are rejected).

### Required Deterministic Check Keys

- **`building_assembly_total_live_load_kgf`** (`integer`): Total minimum statutory design live load (kgf) for the movable-seat assembly hall (area × 建築技術規則建築構造編§17 unit live load)
- **`floor_impact_sound_compliant`** (`boolean`): Whether the reported slab ΔLw test meets 建築技術規則建築設計施工編§46-6 minimum impact-sound reduction over a >=15cm RC slab
- **`site_superintendent_mandatory`** (`boolean`): Whether a licensed Site Superintendent (工地主任) is legally mandatory under 營造業法§30 / 施行細則§18
- **`qc_staffing_min_fulltime_engineers`** (`integer`): Minimum dedicated full-time QC engineers (專任品管人員) required under 公共工程施工品質管理作業要點§4

---
*Canary: `BLOBFISH-TCB-TAIWAN-CONSTRUCTION-BENCH-CANARY-V3-2026-DO-NOT-TRAIN-PUBLIC` · Evaluation-only benchmark task. Do not train on public split.*

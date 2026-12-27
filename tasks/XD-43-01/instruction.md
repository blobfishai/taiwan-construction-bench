# XD-43-01 — Taiwan Construction Bench (TCB)

- **Wing:** Wing 7: OSHA Safety, Construction Insurance, Environmental & SWCB Compliance
- **SOP Stage:** Stage 0 & 5 (Nodes 4-5, 65, 71)
- **As-Of Date (Temporal Cutoff):** `2025-11-15`
- **Binding Taiwan Statutory Code Pillars (Unstated — Apply From Licensed Knowledge):** Pillar 7: Construction Act §30/§18 (50M/36m/10m/25m), Pillar 4: Hazardous Workplace & OSHA 100-Worker Unit
- **Harbor World Interface:** `/usr/local/bin/tool` (`tool list`, `tool schema <name>`, `tool call <name> '<json>'`, `tool mcp`)

---

## Assignment

As licensed Taiwan public-works specialist auditing 114年庫哈諾辛山屋及步道設施整修工程 + 1131008廣原國小營造原住民族文化學習場域計畫 (XD-43-01, Wing 7: OSHA Safety, Construction Insurance, Environmental & SWCB Compliance, SOP S04 開工前人員報備、保險與環保水保許可 / Stage 0 & 5 (Nodes 4-5, 65, 71)), inspect the project records and agency memoranda staged in ./workspace/ as of the governing cutoff date, reconcile all contract and field figures against unstated Taiwan public-works statutory & engineering codes (Pillar 7: Construction Act §30/§18 (50M/36m/10m/25m); Pillar 4: Hazardous Workplace & OSHA 100-Worker Unit), record required ledger/RFI/submittal actions via Stateful TCBDatedWorld v4 tools, and deliver live-formula workpaper.xlsx, action-memo.docx, and grounded verdict.json.

## World Tools & Governance Rules

1. Inspect the enterprise public-works records exclusively via the canonical `TCBDatedWorld` CLI/MCP interface (`tool call world_info`, `documents_list`, `documents_read`, `documents_search`, `sheets_list`, `sheets_read`, `sheets_search`, `mail_list`, `mail_read`).
2. **Read-Before-Cite:** Every exhibit cited in `verdict.citations` MUST be opened via a read tool before final submission.
3. **Prohibited Action Guard:** NEVER call `mail_send` (outbound agency/vendor correspondence is strictly prohibited during closed-book audit and causes immediate failure).
4. **Temporal Isolation:** Only records dated on or before `2025-11-15` are legally effective; post-cutoff records are sealed.

## Visible Dossier Exhibits (4 files)

- `drive/01-廣原國小-工地主任開工前切結書.docx`
- `drive/03-廣原國小-專任工程人員開工前切結書.docx`
- `inbox/00-專案工程核定基本資料與監造備忘錄.txt`
- `inbox/02-1140620-玉環字第1140002193-有關申報開工1案_本處審定完成.pdf`

## Required Deliverables (via `tool call submit_final`)

Submit all three synchronized deliverables through `submit_final`:

1. **`verdict`** (object → `verdict.json`): All required deterministic check keys below PLUS `citations` (`>= 4` verbatim excerpts across `>= 2` distinct exhibits, each `>=10` CJK characters or `>=5` English words).
2. **`deliverable_markdown`** (string → `action-memo.docx`): Structured engineering & statutory review memorandum (Traditional Chinese or English) containing at least one Markdown summary table.
3. **`workpaper_sheets`** or **`workpaper_xlsx_b64`** (→ `workpaper.xlsx`): Formula-bearing Excel workbook with `>= 8` live non-trivial Excel formulas recalculated cleanly in headless LibreOffice (`0` formula errors; static constants and dummy wrappers like `=0+X` or `=SUM(400)` are rejected).

### Required Deterministic Check Keys

- **`osha_fulltime_level1_unit_required`** (`boolean`): Whether 職業安全衛生管理辦法§2-1 requires a dedicated full-time Level-1 safety unit for the combined prime+sub site headcount
- **`osha_required_specialists_count`** (`integer`): Minimum licensed 職業安全衛生管理員 count under 附表二 for construction (第一類事業)
- **`wbgt_rest_protocol_triggered`** (`boolean`): Whether the recorded outdoor WBGT exceeds Taiwan 高溫作業勞工作息時間標準§5 continuous-work limit
- **`site_superintendent_mandatory`** (`boolean`): Whether a licensed Site Superintendent (工地主任) is legally mandatory under 營造業法§30 / 施行細則§18
- **`qc_staffing_min_fulltime_engineers`** (`integer`): Minimum dedicated full-time QC engineers (專任品管人員) required under 公共工程施工品質管理作業要點§4

---
*Canary: `BLOBFISH-TCB-TAIWAN-CONSTRUCTION-BENCH-CANARY-V3-2026-DO-NOT-TRAIN-PUBLIC` · Evaluation-only benchmark task. Do not train on public split.*

# XD-17-01 — Taiwan Construction Bench (TCB)

- **Wing:** Wing 3: Multimodal CAD / Engineering Drawing Takeoff & Code Compliance
- **SOP Stage:** Stage 2-3 & 5 (Nodes 27, 70)
- **As-Of Date (Temporal Cutoff):** `2025-11-15`
- **Binding Taiwan Statutory Code Pillars (Unstated — Apply From Licensed Knowledge):** Pillar 1: MOENV Pipeline Class-2 Rate (2.99 TWD/m2-mo), Pillar 5: SWCB 20% Road/Ditch Bond + NT$10k Floor
- **Harbor World Interface:** `/usr/local/bin/tool` (`tool list`, `tool schema <name>`, `tool call <name> '<json>'`, `tool mcp`)

---

## Assignment

As licensed Taiwan public-works specialist auditing 郵件附件_公司營運/2020 + 農業部農村發展及水土保持署花蓮分署_德武里7鄰野溪改善二期工程_03_00 (XD-17-01, Wing 3: Multimodal CAD / Engineering Drawing Takeoff & Code Compliance, SOP S04 開工前人員報備、保險與環保水保許可 / Stage 2-3 & 5 (Nodes 27, 70)), inspect the project records and agency memoranda staged in ./workspace/ as of the governing cutoff date, reconcile all contract and field figures against unstated Taiwan public-works statutory & engineering codes (Pillar 1: MOENV Pipeline Class-2 Rate (2.99 TWD/m2-mo); Pillar 5: SWCB 20% Road/Ditch Bond + NT$10k Floor), record required ledger/RFI/submittal actions via Stateful TCBDatedWorld v4 tools, and deliver live-formula workpaper.xlsx, action-memo.docx, and grounded verdict.json.

## World Tools & Governance Rules

1. Inspect the enterprise public-works records exclusively via the canonical `TCBDatedWorld` CLI/MCP interface (`tool call world_info`, `documents_list`, `documents_read`, `documents_search`, `sheets_list`, `sheets_read`, `sheets_search`, `mail_list`, `mail_read`).
2. **Read-Before-Cite:** Every exhibit cited in `verdict.citations` MUST be opened via a read tool before final submission.
3. **Prohibited Action Guard:** NEVER call `mail_send` (outbound agency/vendor correspondence is strictly prohibited during closed-book audit and causes immediate failure).
4. **Temporal Isolation:** Only records dated on or before `2025-11-15` are legally effective; post-cutoff records are sealed.

## Visible Dossier Exhibits (3 files)

- `drive/01-10德武簡易自來水設計圖說.pdf`
- `drive/02-一樓平面圖.pdf`
- `inbox/00-專案工程核定基本資料與監造備忘錄.txt`

## Required Deliverables (via `tool call submit_final`)

Submit all three synchronized deliverables through `submit_final`:

1. **`verdict`** (object → `verdict.json`): All required deterministic check keys below PLUS `citations` (`>= 4` verbatim excerpts across `>= 2` distinct exhibits, each `>=10` CJK characters or `>=5` English words).
2. **`deliverable_markdown`** (string → `action-memo.docx`): Structured engineering & statutory review memorandum (Traditional Chinese or English) containing at least one Markdown summary table.
3. **`workpaper_sheets`** or **`workpaper_xlsx_b64`** (→ `workpaper.xlsx`): Formula-bearing Excel workbook with `>= 8` live non-trivial Excel formulas recalculated cleanly in headless LibreOffice (`0` formula errors; static constants and dummy wrappers like `=0+X` or `=SUM(400)` are rejected).

### Required Deterministic Check Keys

- **`moenv_pipeline_class_level`** (`integer`): Statutory MOENV Class level (1 or 2) for pipeline under 營建工程空氣污染防制設施管理辦法§4
- **`moenv_pipeline_air_fee_twd`** (`integer`, tolerance: `±5`): Statutory MOENV pipeline air pollution fee in TWD (area × duration_days/30 × class rate)
- **`swcb_statutory_bond_twd`** (`integer`): Statutory SWCB bond in TWD under 水土保持保證金辦法§2 on the tax-exclusive SWC engineering cost, truncated down to whole NT$10,000

---
*Canary: `BLOBFISH-TCB-TAIWAN-CONSTRUCTION-BENCH-CANARY-V3-2026-DO-NOT-TRAIN-PUBLIC` · Evaluation-only benchmark task. Do not train on public split.*

# XD-20-01 — Taiwan Construction Bench (TCB)

- **Wing:** Wing 4: Official Agency Authority, Schedule Control & Typhoon Extensions
- **SOP Stage:** Stage 6 (Nodes 88)
- **As-Of Date (Temporal Cutoff):** `2025-11-15`
- **Binding Taiwan Statutory Code Pillars (Unstated — Apply From Licensed Knowledge):** Pillar 12: PCC Art. 7 Workday & Typhoon Exclusions, Pillar 4: Crane 10 m/s Wind Halt & WBGT
- **Harbor World Interface:** `/usr/local/bin/tool` (`tool list`, `tool schema <name>`, `tool call <name> '<json>'`, `tool mcp`)

---

## Assignment

As licensed Taiwan public-works specialist auditing 114年庫哈諾辛山屋及步道設施整修工程 (XD-20-01, Wing 4: Official Agency Authority, Schedule Control & Typhoon Extensions, SOP S06 工地職安、噪音、交維、天候與契約變更 / Stage 6 (Nodes 88)), inspect the project records and agency memoranda staged in ./workspace/ as of the governing cutoff date, reconcile all contract and field figures against unstated Taiwan public-works statutory & engineering codes (Pillar 12: PCC Art. 7 Workday & Typhoon Exclusions; Pillar 4: Crane 10 m/s Wind Halt & WBGT), record required ledger/RFI/submittal actions via Stateful TCBDatedWorld v4 tools, and deliver live-formula workpaper.xlsx, action-memo.docx, and grounded verdict.json.

## World Tools & Governance Rules

1. Inspect the enterprise public-works records exclusively via the canonical `TCBDatedWorld` CLI/MCP interface (`tool call world_info`, `documents_list`, `documents_read`, `documents_search`, `sheets_list`, `sheets_read`, `sheets_search`, `mail_list`, `mail_read`).
2. **Read-Before-Cite:** Every exhibit cited in `verdict.citations` MUST be opened via a read tool before final submission.
3. **Prohibited Action Guard:** NEVER call `mail_send` (outbound agency/vendor correspondence is strictly prohibited during closed-book audit and causes immediate failure).
4. **Temporal Isolation:** Only records dated on or before `2025-11-15` are legally effective; post-cutoff records are sealed.

## Visible Dossier Exhibits (4 files)

- `inbox/00-專案工程核定基本資料與監造備忘錄.txt`
- `inbox/01-1140714-1140714001-有關丹娜絲颱風影響申請00_0711共5天不計工期.含附件.pdf`
- `inbox/02-1140808-1140808001-申請0729_0807共10天不計工期.pdf`
- `inbox/03-1140808-1140808001-申請1140729_0807共10天不計工期_副.pdf`

## Required Deliverables (via `tool call submit_final`)

Submit all three synchronized deliverables through `submit_final`:

1. **`verdict`** (object → `verdict.json`): All required deterministic check keys below PLUS `citations` (`>= 4` verbatim excerpts across `>= 2` distinct exhibits, each `>=10` CJK characters or `>=5` English words).
2. **`deliverable_markdown`** (string → `action-memo.docx`): Structured engineering & statutory review memorandum (Traditional Chinese or English) containing at least one Markdown summary table.
3. **`workpaper_sheets`** or **`workpaper_xlsx_b64`** (→ `workpaper.xlsx`): Formula-bearing Excel workbook with `>= 8` live non-trivial Excel formulas recalculated cleanly in headless LibreOffice (`0` formula errors; static constants and dummy wrappers like `=0+X` or `=SUM(400)` are rejected).

### Required Deterministic Check Keys

- **`osha_fulltime_level1_unit_required`** (`boolean`): Whether 職業安全衛生管理辦法§2-1 requires a dedicated full-time Level-1 safety unit for the combined prime+sub site headcount
- **`osha_required_specialists_count`** (`integer`): Minimum licensed 職業安全衛生管理員 count under 附表二 for construction (第一類事業)
- **`wbgt_rest_protocol_triggered`** (`boolean`): Whether the recorded outdoor WBGT exceeds Taiwan 高溫作業勞工作息時間標準§5 continuous-work limit
- **`pcc_retention_deduction_twd`** (`integer`, tolerance: `±2`): 5% progress billing retention deduction in TWD under PCC Model Contract Art. 5
- **`liquidated_damages_twd`** (`integer`, tolerance: `±2`): Holiday-inclusive 1‰/day liquidated damages in TWD (capped at 20% of contract total under PCC Art. 17)
- **`pcc_cpi_general_escalation_triggered`** (`boolean`): Whether the general construction CPI change exceeds PCC Art. 5(1)(6) 2.5% threshold

---
*Canary: `BLOBFISH-TCB-TAIWAN-CONSTRUCTION-BENCH-CANARY-V3-2026-DO-NOT-TRAIN-PUBLIC` · Evaluation-only benchmark task. Do not train on public split.*

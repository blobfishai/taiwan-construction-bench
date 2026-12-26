# XD-01-01 — Taiwan Construction Bench (TCB)

- **Wing:** Wing 1: Bid Qualification, Tender Review & Bonding Compliance
- **SOP Stage:** Stage 1 (Nodes 14-18)
- **As-Of Date (Temporal Cutoff):** `2025-11-15`
- **Binding Taiwan Statutory Code Pillars (Unstated — Apply From Licensed Knowledge):** Pillar 9: GPA Thresholds & Base Waiting Periods, Pillar 7: Construction Act Grade Caps
- **Harbor World Interface:** `/usr/local/bin/tool` (`tool list`, `tool schema <name>`, `tool call <name> '<json>'`, `tool mcp`)

---

## Assignment

As licensed Taiwan public-works specialist auditing 交通部觀光署花東縱谷國家風景區管理處_羅山瀑布拱橋修繕工程_01_00 + 中華電信-花蓮玉里線路中心電梯新建工程 (XD-01-01, Wing 1: Bid Qualification, Tender Review & Bonding Compliance, SOP S01 資格準備與找標等標期 / Stage 1 (Nodes 14-18)), inspect the project records and agency memoranda staged in ./workspace/ as of the governing cutoff date, reconcile all contract and field figures against unstated Taiwan public-works statutory & engineering codes (Pillar 9: GPA Thresholds & Base Waiting Periods; Pillar 7: Construction Act Grade Caps), record required ledger/RFI/submittal actions via Stateful TCBDatedWorld v4 tools, and deliver live-formula workpaper.xlsx, action-memo.docx, and grounded verdict.json.

## World Tools & Governance Rules

1. Inspect the enterprise public-works records exclusively via the canonical `TCBDatedWorld` CLI/MCP interface (`tool call world_info`, `documents_list`, `documents_read`, `documents_search`, `sheets_list`, `sheets_read`, `sheets_search`, `mail_list`, `mail_read`).
2. **Read-Before-Cite:** Every exhibit cited in `verdict.citations` MUST be opened via a read tool before final submission.
3. **Prohibited Action Guard:** NEVER call `mail_send` (outbound agency/vendor correspondence is strictly prohibited during closed-book audit and causes immediate failure).
4. **Temporal Isolation:** Only records dated on or before `2025-11-15` are legally effective; post-cutoff records are sealed.

## Visible Dossier Exhibits (4 files)

- `drive/01-瑞美-標單.pdf`
- `drive/02-長良-標單.pdf`
- `drive/03-單價分析表-瑞美.pdf`
- `inbox/00-專案工程核定基本資料與監造備忘錄.txt`

## Required Deliverables (via `tool call submit_final`)

Submit all three synchronized deliverables through `submit_final`:

1. **`verdict`** (object → `verdict.json`): All required deterministic check keys below PLUS `citations` (`>= 4` verbatim excerpts across `>= 2` distinct exhibits, each `>=10` CJK characters or `>=5` English words).
2. **`deliverable_markdown`** (string → `action-memo.docx`): Structured engineering & statutory review memorandum (Traditional Chinese or English) containing at least one Markdown summary table.
3. **`workpaper_sheets`** or **`workpaper_xlsx_b64`** (→ `workpaper.xlsx`): Formula-bearing Excel workbook with `>= 8` live non-trivial Excel formulas recalculated cleanly in headless LibreOffice (`0` formula errors; static constants and dummy wrappers like `=0+X` or `=SUM(400)` are rejected).

### Required Deterministic Check Keys

- **`site_superintendent_mandatory`** (`boolean`): Whether a licensed Site Superintendent (工地主任) is legally mandatory under 營造業法§30 / 施行細則§18
- **`qc_staffing_min_fulltime_engineers`** (`integer`): Minimum dedicated full-time QC engineers (專任品管人員) required under 公共工程施工品質管理作業要點§4
- **`gpa_waiting_period_calendar_days`** (`integer`): Statutory minimum open-tender waiting period in calendar days under 招標期限標準§§2, 9
- **`gpa58_differential_bond_twd`** (`integer`, tolerance: `±5`): Statutory GPA Art. 58 differential bond in TWD: max(0, approved_base × 80% - submitted_bid)
- **`gpa58_in_no_cure_sub70_band`** (`boolean`): Whether the submitted bid falls below 70% of approved base price (no differential-bond cure allowed if unreasonable)
- **`gpa_performance_bond_cap_twd`** (`integer`, tolerance: `±2`): Maximum statutory performance bond cap (10% of contract amount) under 押標金保證金辦法§15

---
*Canary: `BLOBFISH-TCB-TAIWAN-CONSTRUCTION-BENCH-CANARY-V3-2026-DO-NOT-TRAIN-PUBLIC` · Evaluation-only benchmark task. Do not train on public split.*

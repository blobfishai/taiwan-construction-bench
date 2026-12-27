# XD-04-01 — Taiwan Construction Bench (TCB)

- **Wing:** Wing 1: Bid Qualification, Tender Review & Bonding Compliance
- **SOP Stage:** Stage 3-4 (Nodes 40, 51-56)
- **As-Of Date (Temporal Cutoff):** `2025-11-15`
- **Binding Taiwan Statutory Code Pillars (Unstated — Apply From Licensed Knowledge):** Pillar 9: GPA §58 (Base×80%)-Bid & <70% No-Cure Band, Pillar 9: §53 <=3 Reductions / <=8% Over-Base
- **Harbor World Interface:** `/usr/local/bin/tool` (`tool list`, `tool schema <name>`, `tool call <name> '<json>'`, `tool mcp`)

---

## Assignment

As licensed Taiwan public-works specialist auditing 1130813開標-武陵吊橋災後復建 (XD-04-01, Wing 1: Bid Qualification, Tender Review & Bonding Compliance, SOP S02 開標、減價比減與超底價決標 / Stage 3-4 (Nodes 40, 51-56)), inspect the project records and agency memoranda staged in ./workspace/ as of the governing cutoff date, reconcile all contract and field figures against unstated Taiwan public-works statutory & engineering codes (Pillar 9: GPA §58 (Base×80%)-Bid & <70% No-Cure Band; Pillar 9: §53 <=3 Reductions / <=8% Over-Base), record required ledger/RFI/submittal actions via Stateful TCBDatedWorld v4 tools, and deliver live-formula workpaper.xlsx, action-memo.docx, and grounded verdict.json.

## World Tools & Governance Rules

1. Inspect the enterprise public-works records exclusively via the canonical `TCBDatedWorld` CLI/MCP interface (`tool call world_info`, `documents_list`, `documents_read`, `documents_search`, `sheets_list`, `sheets_read`, `sheets_search`, `mail_list`, `mail_read`).
2. **Read-Before-Cite:** Every exhibit cited in `verdict.citations` MUST be opened via a read tool before final submission.
3. **Prohibited Action Guard:** NEVER call `mail_send` (outbound agency/vendor correspondence is strictly prohibited during closed-book audit and causes immediate failure).
4. **Temporal Isolation:** Only records dated on or before `2025-11-15` are legally effective; post-cutoff records are sealed.

## Visible Dossier Exhibits (4 files)

- `drive/03-113武陵吊橋-品質與施工計畫書1.pdf`
- `inbox/00-專案工程核定基本資料與監造備忘錄.txt`
- `inbox/01-1140321-延鄉財字第1140004423-所送油漆送審資料同意備查.pdf`
- `inbox/02-20250718084733.pdf`

## Required Deliverables (via `tool call submit_final`)

Submit all three synchronized deliverables through `submit_final`:

1. **`verdict`** (object → `verdict.json`): All required deterministic check keys below PLUS `citations` (`>= 4` verbatim excerpts across `>= 2` distinct exhibits, each `>=10` CJK characters or `>=5` English words).
2. **`deliverable_markdown`** (string → `action-memo.docx`): Structured engineering & statutory review memorandum (Traditional Chinese or English) containing at least one Markdown summary table.
3. **`workpaper_sheets`** or **`workpaper_xlsx_b64`** (→ `workpaper.xlsx`): Formula-bearing Excel workbook with `>= 8` live non-trivial Excel formulas recalculated cleanly in headless LibreOffice (`0` formula errors; static constants and dummy wrappers like `=0+X` or `=SUM(400)` are rejected).

### Required Deterministic Check Keys

- **`gpa_waiting_period_calendar_days`** (`integer`): Statutory minimum open-tender waiting period in calendar days under 招標期限標準§§2, 9
- **`gpa58_differential_bond_twd`** (`integer`, tolerance: `±5`): Statutory GPA Art. 58 differential bond in TWD: max(0, approved_base × 80% - submitted_bid)
- **`gpa58_in_no_cure_sub70_band`** (`boolean`): Whether the submitted bid falls below 70% of approved base price (no differential-bond cure allowed if unreasonable)
- **`gpa_performance_bond_cap_twd`** (`integer`, tolerance: `±2`): Maximum statutory performance bond cap (10% of contract amount) under 押標金保證金辦法§15

---
*Canary: `BLOBFISH-TCB-TAIWAN-CONSTRUCTION-BENCH-CANARY-V3-2026-DO-NOT-TRAIN-PUBLIC` · Evaluation-only benchmark task. Do not train on public split.*

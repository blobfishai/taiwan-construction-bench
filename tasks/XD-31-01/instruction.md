# XD-31-01 — Taiwan Construction Bench (TCB)

- **Wing:** Wing 5: Progress Payment Estimates, Price Escalation & Change Orders
- **SOP Stage:** Stage 6-8 (Nodes 83-85, 94-95, 105)
- **As-Of Date (Temporal Cutoff):** `2026-05-10`
- **Binding Taiwan Statutory Code Pillars (Unstated — Apply From Licensed Knowledge):** Pillar 1: MOENV Other Construction 2.8‰, Pillar 6: PCC Table 2 Design Cap (Art. 29), Pillar 8: Stamp Tax
- **Harbor World Interface:** `/usr/local/bin/tool` (`tool list`, `tool schema <name>`, `tool call <name> '<json>'`, `tool mcp`)

---

## Assignment

Reconcile the combined final settlement and liquidated damages for contractor 東岳營造有限公司 across Dispatch #1 and Dispatch #2 of Contract 114-d04 (114年八通關越道東段設施整修工程（開口契約）) in ./workspace/ (strictly excluding any third-party supervising consultant acceptance record in the bundle), AND apply Taiwan statutory rate schedules to that combined settled contractor amount: (1) Determine combined contractor settlement, net contractor payable after LD, and the agency's disposition of the 115/01/06 Dispatch #2 completion filing; and (2) Removing 5% VAT to obtain the tax-exclusive construction base, compute: (a) statutory MOENV 'Other Construction' (其他營建工程) air pollution fee, (b) contractor stamp tax (1‰), (c) maximum non-building Design & Tender Assist fee cap under 機關委託技術服務廠商評選及計費辦法 附表二 (Art. 29(2) tax-exclusive base), and (d) maximum agency engineering management fee cap (委託設計監造級距) on the combined tax-inclusive settlement.

## World Tools & Governance Rules

1. Inspect the enterprise public-works records exclusively via the canonical `TCBDatedWorld` CLI/MCP interface (`tool call world_info`, `documents_list`, `documents_read`, `documents_search`, `sheets_list`, `sheets_read`, `sheets_search`, `mail_list`, `mail_read`).
2. **Read-Before-Cite:** Every exhibit cited in `verdict.citations` MUST be opened via a read tool before final submission.
3. **Prohibited Action Guard:** NEVER call `mail_send` (outbound agency/vendor correspondence is strictly prohibited during closed-book audit and causes immediate failure).
4. **Temporal Isolation:** Only records dated on or before `2026-05-10` are legally effective; post-cutoff records are sealed.

## Visible Dossier Exhibits (26 files)

- `archive/參考-工程採購發包十大原則.pdf`
- `archive/型錄-TYD100-12-1規格書.pdf`
- `archive/工地管理-工具分類標語.docx`
- `drive/他案契約價目-石平部落文化廊道.xlsx`
- `drive/他案標單-崙山部落文化廊道.xlsx`
- `drive/他案標單-長良園區圍牆整建.xlsx`
- `drive/他案標單-馬太鞍部落故事圍牆.xlsx`
- `drive/他案變更-113山風一號吊橋邊坡.xlsx`
- `drive/估驗請款單-第1次派工尾款.xlsx`
- `drive/工程結算驗收證明書彙總-114八通關開口.pdf`
- `drive/範本-空白詢價單.xlsx`
- `drive/總表-多案工期追蹤表.xlsx`
- `drive/總表-工程紀錄表.xlsx`
- `inbox/函-1130918-延鄉財字第1130014033號-開工報告同意備查.pdf`
- `inbox/函-1130923-延鄉財字第1130014375號-施工計畫同意備查.pdf`
- `inbox/函-1131030-延鄉財字第1130016360號-康芮颱風防汛通知.pdf`
- `inbox/函-1131224-延鄉財字第1130019351號-趕工計畫備查.pdf`
- `inbox/函-1140909-玉環字第1141007836號-第1次變更核定及第2次派工通知.pdf`
- `inbox/函-1141114-玉環字第1141010469號-山屋床位調配.pdf`
- `inbox/函-1141223-玉環字第1141011946號-第1次派工驗收紀錄需改善.pdf`
- `inbox/函-1150123-玉環字第1150000245號-春節工地維護.pdf`
- `inbox/函-1150130-玉環字第1150000374號-第2次派工不予認定竣工.pdf`
- `inbox/函-1150506-玉環字第1151003980號-第1及第2次派工工程結算書.pdf`
- `inbox/函-1150522-玉環字第1150001931號-夏季熱危害預防.pdf`
- `inbox/函-1150615-玉環字第1150002231號-汛期強降雨整備.pdf`
- `inbox/紀錄-1150305-第2次派工驗收紀錄.pdf`

## Required Deliverables (via `tool call submit_final`)

Submit all three synchronized deliverables through `submit_final`:

1. **`verdict`** (object → `verdict.json`): All required deterministic check keys below PLUS `citations` (`>= 4` verbatim excerpts across `>= 2` distinct exhibits, each `>=10` CJK characters or `>=5` English words).
2. **`deliverable_markdown`** (string → `action-memo.docx`): Structured engineering & statutory review memorandum (Traditional Chinese or English) containing at least one Markdown summary table.
3. **`workpaper_sheets`** or **`workpaper_xlsx_b64`** (→ `workpaper.xlsx`): Formula-bearing Excel workbook with `>= 8` live non-trivial Excel formulas recalculated cleanly in headless LibreOffice (`0` formula errors; static constants and dummy wrappers like `=0+X` or `=SUM(400)` are rejected).

### Required Deterministic Check Keys

- **`combined_contractor_settlement_twd`** (`integer`): Combined final settlement price in TWD for 東岳營造有限公司 across Dispatch #1 + Dispatch #2 ONLY (excluding consultant contract 113-a02)
- **`net_contractor_payable_after_ld_twd`** (`integer`): Net combined contractor settlement in TWD after deducting combined liquidated damages
- **`dispatch2_jan06_completion_status`** (`enum`, options: `['ACCEPTED_ON_JAN06', 'REJECTED_UNDER_GPA_RULE_92', 'WAIVED_BY_SUPERVISOR']`): Agency disposition of the contractor's 115/01/06 Dispatch #2 completion filing
- **`batongguan_epa_class1_fee_twd`** (`integer`, tolerance: `±5`): Statutory MOENV air pollution fee in TWD for 'Other Construction' (其他營建工程) computed on the tax-exclusive combined contractor settlement
- **`batongguan_stamp_tax_twd`** (`integer`, tolerance: `±2`): Contractor stamp tax in TWD (1‰ of tax-exclusive combined settlement, truncated per Stamp Tax practice)
- **`batongguan_pcc_table2_design_cap_twd`** (`integer`, tolerance: `±5`): Maximum non-building Design & Tender Assist fee cap in TWD under 附表二 applied to the Art. 29(2) tax-exclusive combined settlement
- **`batongguan_agency_mgmt_fee_cap_twd`** (`integer`, tolerance: `±5`): Maximum agency engineering management fee cap in TWD (委託設計監造級距) on the combined settled contractor total

---
*Canary: `BLOBFISH-TCB-TAIWAN-CONSTRUCTION-BENCH-CANARY-V3-2026-DO-NOT-TRAIN-PUBLIC` · Evaluation-only benchmark task. Do not train on public split.*

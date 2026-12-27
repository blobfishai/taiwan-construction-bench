# XD-26-01 — Taiwan Construction Bench (TCB)

- **Wing:** Wing 5: Progress Payment Estimates, Price Escalation & Change Orders
- **SOP Stage:** S07 · Stage 6 (Nodes 83-85)
- **As-Of Date (Temporal Cutoff):** `2025-06-15`
- **Binding Taiwan Statutory Code Pillars (Unstated — Apply From Licensed Knowledge):** Pillar 12: 5% Retention & 15+15 Workday Pay SLA, Pillar 8: Stamp Tax & VAT Base Reconciliation, Pillar 6: PCC Table 2 Supervision & Agency Mgmt Cap, Pillar 1: MOENV Bridge Class-2 Rate
- **Harbor World Interface:** `/usr/local/bin/tool` (`tool list`, `tool schema <name>`, `tool call <name> '<json>'`, `tool mcp`)

---

## Assignment

Audit the 1st Change Order (第一次變更設計) for 113年0403地震武陵吊橋災後復建工程 (Contract 113-036) from ./workspace/ AND compute four statutory Taiwan public-works compliance benchmarks: (1) Reconcile the 6 newly negotiated items subtotal, total project budget overrun vs. NT$6,690,000, and revised calendar-day duration from the change-order package; (2) Compute exact incremental contractor stamp tax on the 1st Change Order addition (removing 5% VAT per MOF rulings), the maximum agency engineering management fee cap on the revised contract total (委託設計監造累退級距), the maximum non-building Supervision (監造) fee cap under 機關委託技術服務廠商評選及計費辦法 附表二 after removing 5% VAT from the revised contract price per Article 29(2), and Taiwan MOENV's statutory Class-2 air pollution fee rate (TWD/m2-month) for Bridge Engineering (橋樑工程第二級費率).

## World Tools & Governance Rules

1. Inspect the enterprise public-works records exclusively via the canonical `TCBDatedWorld` CLI/MCP interface (`tool call world_info`, `documents_list`, `documents_read`, `documents_search`, `sheets_list`, `sheets_read`, `sheets_search`, `mail_list`, `mail_read`).
2. **Read-Before-Cite:** Every exhibit cited in `verdict.citations` MUST be opened via a read tool before final submission.
3. **Prohibited Action Guard:** NEVER call `mail_send` (outbound agency/vendor correspondence is strictly prohibited during closed-book audit and causes immediate failure).
4. **Temporal Isolation:** Only records dated on or before `2025-06-15` are legally effective; post-cutoff records are sealed.

## Visible Dossier Exhibits (26 files)

- `archive/他案送審-106瓦拉米太陽能比較表.pdf`
- `archive/參考-工程採購發包十大原則.pdf`
- `archive/型錄-TYD100-12-1規格書.pdf`
- `archive/工地管理-工具分類標語.docx`
- `drive/他案契約價目-石平部落文化廊道.xlsx`
- `drive/他案標單-長良園區圍牆整建.xlsx`
- `drive/他案變更-113山風一號吊橋邊坡.xlsx`
- `drive/第一次變更設計詳細價目表-武陵吊橋.pdf`
- `drive/第一次變更設計說明書-武陵吊橋.pdf`
- `drive/第一次變更議價標單-武陵吊橋.xlsx`
- `drive/範本-空白詢價單.xlsx`
- `drive/總表-多案工期追蹤表.xlsx`
- `drive/總表-工程紀錄表.xlsx`
- `inbox/函-1131216-延鄉財字第1130018947號-第一次契約變更議價通知.pdf`
- `inbox/函-1140207-延鄉財字第1140001847號-同意春節9天不計工期.pdf`
- `inbox/函-1140509-玉環字第1140001719號-申報開工審定完成.pdf`
- `inbox/函-1140513-玉環字第1141004021號-品質計畫審定完成.pdf`
- `inbox/函-1140730-玉環字第1141006369號-箱籠材料核定.pdf`
- `inbox/函-1140804-玉環字第1141006511號-植草袋材料審定.pdf`
- `inbox/函-1141114-玉環字第1141010469號-山屋床位調配.pdf`
- `inbox/函-1150115-玉環字第11510000634號-春節維護措施.pdf`
- `inbox/函-1150123-玉環字第1150000245號-春節工地維護.pdf`
- `inbox/函-1150522-玉環字第1150001931號-夏季熱危害預防.pdf`
- `inbox/函-1150615-玉環字第1150002231號-汛期強降雨整備.pdf`
- `inbox/發文-1131104-申請康芮颱風2天不計工期.docx`
- `inbox/訂購單-庚廠商木業-太平洋鐵木.pdf`

## Required Deliverables (via `tool call submit_final`)

Submit all three synchronized deliverables through `submit_final`:

1. **`verdict`** (object → `verdict.json`): All required deterministic check keys below PLUS `citations` (`>= 4` verbatim excerpts across `>= 2` distinct exhibits, each `>=10` CJK characters or `>=5` English words).
2. **`deliverable_markdown`** (string → `action-memo.docx`): Structured engineering & statutory review memorandum (Traditional Chinese or English) containing at least one Markdown summary table.
3. **`workpaper_sheets`** or **`workpaper_xlsx_b64`** (→ `workpaper.xlsx`): Formula-bearing Excel workbook with `>= 8` live non-trivial Excel formulas recalculated cleanly in headless LibreOffice (`0` formula errors; static constants and dummy wrappers like `=0+X` or `=SUM(400)` are rejected).

### Required Deterministic Check Keys

- **`six_new_items_negotiated_subtotal_twd`** (`integer`): Direct cost subtotal in TWD of the 6 newly negotiated items (壹.一.1.16-1.21)
- **`total_project_budget_overrun_twd`** (`integer`): Amount in TWD by which revised contract + indirect engineering costs exceeds NT$6,690,000 approved funding ceiling
- **`change_order_revised_duration_days`** (`integer`): Revised construction duration in calendar days after the 1st Change Order
- **`wuling_co1_incremental_stamp_tax_twd`** (`integer`, tolerance: `±2`): Incremental contractor stamp tax in TWD on the Change Order #1 net addition (1‰ on tax-exclusive addition, truncated per Stamp Tax practice)
- **`wuling_revised_agency_mgmt_fee_cap_twd`** (`integer`, tolerance: `±5`): Maximum agency engineering management fee cap in TWD (委託設計監造級距) on the CO#1 revised contract price
- **`wuling_pcc_table2_supervision_cap_twd`** (`integer`, tolerance: `±5`): Maximum non-building Supervision (監造) fee cap in TWD under 附表二 applied to the Art. 29(2) tax-exclusive revised construction cost
- **`moenv_bridge_class2_rate_twd_m2_mo`** (`decimal`, tolerance: `±0.01`): Statutory MOENV Class-2 air pollution control fee rate in TWD per m2-month for Bridge Engineering (橋樑工程第二級費率)

---
*Canary: `BLOBFISH-TCB-TAIWAN-CONSTRUCTION-BENCH-CANARY-V3-2026-DO-NOT-TRAIN-PUBLIC` · Evaluation-only benchmark task. Do not train on public split.*

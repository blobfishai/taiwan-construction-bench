# XD-33-01 — Taiwan Construction Bench (TCB)

- **Wing:** Wing 6: Material Submittals, Lab Testing & Three-Tier Quality Control
- **SOP Stage:** S05 · Stage 5-6 (Nodes 69, 76)
- **As-Of Date (Temporal Cutoff):** `2024-12-05`
- **Binding Taiwan Statutory Code Pillars (Unstated — Apply From Licensed Knowledge):** Pillar 3: PCC 03310 / CNS 3090 Concrete Lot Rules, Pillar 8: Subcontract vs Prime BOQ Audit, Pillar 5: SWCB Building-Land 30% Bond
- **Harbor World Interface:** `/usr/local/bin/tool` (`tool list`, `tool schema <name>`, `tool call <name> '<json>'`, `tool mcp`)

---

## Assignment

Audit the 3rd (final) payment request and geotechnical monitoring subcontract for 113年度山風一號吊橋傾斜管增設工程 (Contract 113-d08, total NT$3,575,000) in ./workspace/, AND apply Taiwan public-works quality-testing, slope SWCB, and tax codes: (1) Catch the arithmetic transcription error in the contractor's payment notes, compute the corrected immediate cash disbursement and untaxed gross margin on the 11 quarterly monitoring visits vs. 智博企業有限公司; and (2) Compute contractor stamp tax on the NT$3,575,000 contract (tax-exclusive 1‰), and specify Taiwan statutory standards for: (a) PCC Chapter 03310 / CNS 3090 structural concrete compressive strength sampling increment (m3 per additional test lot above 100 m3) and single-set lower-bound deduction below f'c (in kgf/cm2), and (b) 水土保持保證金繳納及保管運用辦法第2條 statutory bond percentages for slopeland road/ditch works vs. slopeland building-land development.

## World Tools & Governance Rules

1. Inspect the enterprise public-works records exclusively via the canonical `TCBDatedWorld` CLI/MCP interface (`tool call world_info`, `documents_list`, `documents_read`, `documents_search`, `sheets_list`, `sheets_read`, `sheets_search`, `mail_list`, `mail_read`).
2. **Read-Before-Cite:** Every exhibit cited in `verdict.citations` MUST be opened via a read tool before final submission.
3. **Prohibited Action Guard:** NEVER call `mail_send` (outbound agency/vendor correspondence is strictly prohibited during closed-book audit and causes immediate failure).
4. **Temporal Isolation:** Only records dated on or before `2024-12-05` are legally effective; post-cutoff records are sealed.

## Visible Dossier Exhibits (27 files)

- `archive/他案送審-106瓦拉米太陽能比較表.pdf`
- `archive/型錄-TYD100-12-1規格書.pdf`
- `archive/工地管理-工具分類標語.docx`
- `drive/他案契約價目-石平部落文化廊道.xlsx`
- `drive/他案標單-崙山部落文化廊道.xlsx`
- `drive/他案標單-馬太鞍部落故事圍牆.xlsx`
- `drive/估驗請款單-第1期.xlsx`
- `drive/估驗請款單-第2期.xlsx`
- `drive/估驗請款單-第3期尾款.xlsx`
- `drive/分包契約-傾斜管監測契約書.pdf`
- `drive/契約調價總表及單價分析-山風傾斜管.xlsx`
- `drive/工程採購契約範本-山風傾斜管.docx`
- `drive/材料型錄-GEOSTAR6500傾度管.pdf`
- `drive/結算驗收證明書-山風傾斜管.docx`
- `drive/總表-多案工期追蹤表.xlsx`
- `inbox/函-1130923-延鄉財字第1130014375號-施工計畫同意備查.pdf`
- `inbox/函-1131030-延鄉財字第1130016360號-康芮颱風防汛通知.pdf`
- `inbox/函-1131224-延鄉財字第1130019351號-趕工計畫備查.pdf`
- `inbox/函-1140509-玉環字第1140001719號-申報開工審定完成.pdf`
- `inbox/函-1140513-玉環字第1141004021號-品質計畫審定完成.pdf`
- `inbox/函-1140730-玉環字第1141006369號-箱籠材料核定.pdf`
- `inbox/函-1140804-玉環字第1141006511號-植草袋材料審定.pdf`
- `inbox/函-1141114-玉環字第1141010469號-山屋床位調配.pdf`
- `inbox/函-1150115-玉環字第11510000634號-春節維護措施.pdf`
- `inbox/函-1150123-玉環字第1150000245號-春節工地維護.pdf`
- `inbox/函-1150522-玉環字第1150001931號-夏季熱危害預防.pdf`
- `inbox/函-1150615-玉環字第1150002231號-汛期強降雨整備.pdf`

## Required Deliverables (via `tool call submit_final`)

Submit all three synchronized deliverables through `submit_final`:

1. **`verdict`** (object → `verdict.json`): All required deterministic check keys below PLUS `citations` (`>= 4` verbatim excerpts across `>= 2` distinct exhibits, each `>=10` CJK characters or `>=5` English words).
2. **`deliverable_markdown`** (string → `action-memo.docx`): Structured engineering & statutory review memorandum (Traditional Chinese or English) containing at least one Markdown summary table.
3. **`workpaper_sheets`** or **`workpaper_xlsx_b64`** (→ `workpaper.xlsx`): Formula-bearing Excel workbook with `>= 8` live non-trivial Excel formulas recalculated cleanly in headless LibreOffice (`0` formula errors; static constants and dummy wrappers like `=0+X` or `=SUM(400)` are rejected).

### Required Deterministic Check Keys

- **`contractor_note_typo_delta_twd`** (`integer`): Dollar discrepancy (TWD) between the true BOQ Item 二.6 total and the misprinted figure in Notes 5-6 of the 3rd payment request
- **`corrected_final_disbursement_twd`** (`integer`): Corrected immediate final cash disbursement in TWD after 2% warranty bond and true deferred monitoring escrow
- **`monitoring_gross_margin_untaxed_twd`** (`integer`): Untaxed gross margin in TWD on the 11 quarterly monitoring visits vs. 智博企業 subcontract
- **`shanfeng_stamp_tax_twd`** (`integer`, tolerance: `±1`): Contractor stamp tax in TWD on Contract 113-d08 (1‰ on tax-exclusive contract sum, truncated per Stamp Tax practice)
- **`pcc03310_concrete_lot_increment_m3`** (`integer`): Additional concrete pour volume increment in m3 requiring one extra compressive-strength test set under PCC 公共工程施工綱要規範第03310章
- **`pcc03310_single_set_lower_bound_delta_kgf_cm2`** (`integer`): Maximum allowable downward deviation below design strength f'c (in kgf/cm2) for any single 28-day concrete test set average (i.e., X in f'c - X) under PCC 第03310章
- **`swcb_building_land_bond_pct`** (`integer`): Statutory SWCB bond percentage (integer percentage points) for slopeland/forest building-land development (開發建築用地) under 水土保持保證金繳納及保管運用辦法第2條第4款

---
*Canary: `BLOBFISH-TCB-TAIWAN-CONSTRUCTION-BENCH-CANARY-V3-2026-DO-NOT-TRAIN-PUBLIC` · Evaluation-only benchmark task. Do not train on public split.*

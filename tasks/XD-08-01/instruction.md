# XD-08-01 — Taiwan Construction Bench (TCB)

- **Wing:** Wing 2: BOQ Pricing, Unit-Price Analysis & Subcontractor Procurement
- **SOP Stage:** S02 · Stage 2-3 (Nodes 32-33, 37, 41)
- **As-Of Date (Temporal Cutoff):** `2026-08-09`
- **Binding Taiwan Statutory Code Pillars (Unstated — Apply From Licensed Knowledge):** Pillar 6: PCC Table 2 Non-Building Fees, Pillar 8: 5% VAT Tax-Exclusive Decomposition, Pillar 5: SWCB Sports-Ground Bond, Pillar 1: MOENV Road Rate
- **Harbor World Interface:** `/usr/local/bin/tool` (`tool list`, `tool schema <name>`, `tool call <name> '<json>'`, `tool mcp`)

---

## Assignment

As chief estimator for 東岳營造有限公司 on 瑞穗鄉瑞美運動公園環境改善計畫, perform BOTH (1) a subcontractor quote audit of 甲廠商瀝青, 乙廠商瀝青, 丙廠商涵管, and 丁廠商電纜 against the awarded prime BOQ in the 瑞美運動 sheet of 契約標單項目比重總表.xlsx (whose untaxed direct engineering subtotal represents the Art. 29(2) tax-exclusive construction cost base 建造費用), AND (2) Taiwan public-works statutory benchmark calculations applying: (a) 機關委託技術服務廠商評選及計費辦法 附表二 (non-building public-works progressive schedule for Design & Tender Assist and for Supervision) on that exact untaxed 瑞美運動 BOQ subtotal, (b) 水土保持保證金繳納及保管運用辦法第2條 for a slopeland park/sports-ground grading SWC plan of that exact engineering cost (applying BOTH the statutory percentage for park/sports grounds AND the statutory NT$10,000 truncation rule 未滿萬元部分不計), and (c) 環境部營建工程空氣污染防制費收費費率 for Class-2 Road Engineering (道路工程第二級費率).

## World Tools & Governance Rules

1. Inspect the enterprise public-works records exclusively via the canonical `TCBDatedWorld` CLI/MCP interface (`tool call world_info`, `documents_list`, `documents_read`, `documents_search`, `sheets_list`, `sheets_read`, `sheets_search`, `mail_list`, `mail_read`).
2. **Read-Before-Cite:** Every exhibit cited in `verdict.citations` MUST be opened via a read tool before final submission.
3. **Prohibited Action Guard:** NEVER call `mail_send` (outbound agency/vendor correspondence is strictly prohibited during closed-book audit and causes immediate failure).
4. **Temporal Isolation:** Only records dated on or before `2026-08-09` are legally effective; post-cutoff records are sealed.

## Visible Dossier Exhibits (27 files)

- `archive/他案送審-106瓦拉米太陽能比較表.pdf`
- `archive/參考-工程採購發包十大原則.pdf`
- `archive/型錄-TYD100-12-1規格書.pdf`
- `archive/工地管理-工具分類標語.docx`
- `drive/他案契約價目-石平部落文化廊道.xlsx`
- `drive/他案標單-崙山部落文化廊道.xlsx`
- `drive/他案標單-長良園區圍牆整建.xlsx`
- `drive/他案標單-馬太鞍部落故事圍牆.xlsx`
- `drive/他案變更-113山風一號吊橋邊坡.xlsx`
- `drive/契約標單項目比重總表.xlsx`
- `drive/總表-多案工期追蹤表.xlsx`
- `drive/總表-工程紀錄表.xlsx`
- `inbox/函-1130918-延鄉財字第1130014033號-開工報告同意備查.pdf`
- `inbox/函-1130923-延鄉財字第1130014375號-施工計畫同意備查.pdf`
- `inbox/函-1131030-延鄉財字第1130016360號-康芮颱風防汛通知.pdf`
- `inbox/函-1131224-延鄉財字第1130019351號-趕工計畫備查.pdf`
- `inbox/函-1140509-玉環字第1140001719號-申報開工審定完成.pdf`
- `inbox/函-1140513-玉環字第1141004021號-品質計畫審定完成.pdf`
- `inbox/函-1140730-玉環字第1141006369號-箱籠材料核定.pdf`
- `inbox/函-1140804-玉環字第1141006511號-植草袋材料審定.pdf`
- `inbox/函-1141114-玉環字第1141010469號-山屋床位調配.pdf`
- `inbox/函-1150615-玉環字第1150002231號-汛期強降雨整備.pdf`
- `inbox/報價單-丁廠商電纜-瑞美運動公園.pdf`
- `inbox/報價單-丙廠商涵管-瑞美運動公園.pdf`
- `inbox/報價單-乙廠商瀝青-瑞美運動公園.png`
- `inbox/報價單-甲廠商瀝青-瑞美運動公園.pdf`
- `inbox/詢價單-混凝土210kgf-瑞美運動公園.pdf`

## Required Deliverables (via `tool call submit_final`)

Submit all three synchronized deliverables through `submit_final`:

1. **`verdict`** (object → `verdict.json`): All required deterministic check keys below PLUS `citations` (`>= 4` verbatim excerpts across `>= 2` distinct exhibits, each `>=10` CJK characters or `>=5` English words).
2. **`deliverable_markdown`** (string → `action-memo.docx`): Structured engineering & statutory review memorandum (Traditional Chinese or English) containing at least one Markdown summary table.
3. **`workpaper_sheets`** or **`workpaper_xlsx_b64`** (→ `workpaper.xlsx`): Formula-bearing Excel workbook with `>= 8` live non-trivial Excel formulas recalculated cleanly in headless LibreOffice (`0` formula errors; static constants and dummy wrappers like `=0+X` or `=SUM(400)` are rejected).

### Required Deterministic Check Keys

- **`luhui_asphalt_tax_inc_twd`** (`integer`): 甲廠商瀝青 total quoted amount in TWD including 5% VAT
- **`asphalt_prime_vs_lowest_sub_untaxed_margin_twd`** (`integer`): Untaxed gross spread in TWD: Prime BOQ asphalt subtotal minus lowest asphalt subcontractor untaxed subtotal
- **`negative_margin_cable_spec`** (`enum`, options: `['XLPE_22MM_3C', 'XLPE_14MM_3C', 'XLPE_2MM_3C', 'NONE']`): Which XLPE cable specification in 丁廠商電纜's quote has a quoted unit price per meter exceeding our Prime BOQ unit price?
- **`ruimei_pcc_table2_design_fee_cap_twd`** (`integer`, tolerance: `±5`): Maximum Design & Tender Assist fee cap in TWD under 機關委託技術服務廠商評選及計費辦法 附表二 (non-building) on the project's exact untaxed direct construction BOQ subtotal
- **`ruimei_pcc_table2_supervision_fee_cap_twd`** (`integer`, tolerance: `±5`): Maximum Supervision (監造) fee cap in TWD under 附表二 (non-building) on the project's exact untaxed direct construction BOQ subtotal
- **`swcb_park_sports_ground_bond_twd`** (`integer`): Statutory SWCB bond in TWD under 水土保持保證金繳納及保管運用辦法第2條 for a park/sports-ground grading project with approved SWC engineering cost equal to the 瑞美運動 BOQ subtotal (rounded down to whole NT$10,000 per Art. 2(3))
- **`moenv_road_class2_rate_twd_m2_mo`** (`decimal`, tolerance: `±0.01`): Statutory MOENV Class-2 air pollution control fee rate in TWD per m2-month for Road Engineering (道路工程第二級費率)

---
*Canary: `BLOBFISH-TCB-TAIWAN-CONSTRUCTION-BENCH-CANARY-V3-2026-DO-NOT-TRAIN-PUBLIC` · Evaluation-only benchmark task. Do not train on public split.*

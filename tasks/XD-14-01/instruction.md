# XD-14-01 — Taiwan Construction Bench (TCB)

- **Wing:** Wing 3: Multimodal CAD / Engineering Drawing Takeoff & Code Compliance
- **SOP Stage:** S04 · Stage 2-3 (Nodes 27, 29, 32-33)
- **As-Of Date (Temporal Cutoff):** `2025-10-16`
- **Binding Taiwan Statutory Code Pillars (Unstated — Apply From Licensed Knowledge):** Pillar 2: Building Tech Rules §17 Live Loads & §46-6 Acoustics, Pillar 1: MOENV RC Building 2.65 Fee, Pillar 6: Agency Engineering Mgmt Fee Cap, Pillar 8: Stamp Tax 1‰ Tax-Exclusive
- **Harbor World Interface:** `/usr/local/bin/tool` (`tool list`, `tool schema <name>`, `tool call <name> '<json>'`, `tool mcp`)

---

## Assignment

As chief civil/architectural PE reviewing the tender package for 卓溪鄉中平活動中心興建工程 (2-story RC community activity center with multipurpose movable-seat assembly hall, 10-person elevator, published budget NT$25,674,600 tax-inclusive, 300-calendar-day duration), perform a comprehensive pre-bid multimodal & statutory audit strictly from ./workspace/ and Taiwan codes: (1) Cross-audit ALL architectural plan sheets (scanned & vector) against the blank BOQ to compute total gross floor area (1F + 2F + roof penthouse) and discover the single largest dimensional conflict (in cm) between the latest primary floor plan and the blank BOQ (unhinted); and (2) Apply Taiwan Building Technical Rules (建築技術規則建築構造編第17條 & 建築設計施工編第46條之6), MOENV RC Building Construction Air Pollution Fee statutory rate schedule (using the building footprint area from the drawings and 300-day duration at 30 days/month), Taiwan Stamp Tax Act & MOF tax-exclusive ruling (assuming award at the exact published budget), and Central Government Agency Engineering Management Fee cap (委託設計監造累退費率).

## World Tools & Governance Rules

1. Inspect the enterprise public-works records exclusively via the canonical `TCBDatedWorld` CLI/MCP interface (`tool call world_info`, `documents_list`, `documents_read`, `documents_search`, `sheets_list`, `sheets_read`, `sheets_search`, `mail_list`, `mail_read`).
2. **Read-Before-Cite:** Every exhibit cited in `verdict.citations` MUST be opened via a read tool before final submission.
3. **Prohibited Action Guard:** NEVER call `mail_send` (outbound agency/vendor correspondence is strictly prohibited during closed-book audit and causes immediate failure).
4. **Temporal Isolation:** Only records dated on or before `2025-10-16` are legally effective; post-cutoff records are sealed.

## Visible Dossier Exhibits (24 files)

- `archive/他案送審-106瓦拉米太陽能比較表.pdf`
- `archive/參考-工程採購發包十大原則.pdf`
- `archive/型錄-TYD100-12-1規格書.pdf`
- `drive/他案契約價目-石平部落文化廊道.xlsx`
- `drive/他案標單-崙山部落文化廊道.xlsx`
- `drive/他案標單-馬太鞍部落故事圍牆.xlsx`
- `drive/工程採購契約範本-中平活動中心.docx`
- `drive/工程設計圖說-建築平面及門窗詳圖.pdf`
- `drive/投標須知-中平活動中心.docx`
- `drive/招標公告-卓溪鄉中平活動中心興建工程.pdf`
- `drive/空白標單-卓溪鄉中平活動中心興建工程.xlsx`
- `drive/範本-空白詢價單.xlsx`
- `drive/總表-多案工期追蹤表.xlsx`
- `drive/總表-工程紀錄表.xlsx`
- `inbox/函-1130923-延鄉財字第1130014375號-施工計畫同意備查.pdf`
- `inbox/函-1131224-延鄉財字第1130019351號-趕工計畫備查.pdf`
- `inbox/函-1140509-玉環字第1140001719號-申報開工審定完成.pdf`
- `inbox/函-1140513-玉環字第1141004021號-品質計畫審定完成.pdf`
- `inbox/函-1140730-玉環字第1141006369號-箱籠材料核定.pdf`
- `inbox/函-1140804-玉環字第1141006511號-植草袋材料審定.pdf`
- `inbox/函-1141114-玉環字第1141010469號-山屋床位調配.pdf`
- `inbox/函-1150123-玉環字第1150000245號-春節工地維護.pdf`
- `inbox/函-1150522-玉環字第1150001931號-夏季熱危害預防.pdf`
- `inbox/函-1150615-玉環字第1150002231號-汛期強降雨整備.pdf`

## Required Deliverables (via `tool call submit_final`)

Submit all three synchronized deliverables through `submit_final`:

1. **`verdict`** (object → `verdict.json`): All required deterministic check keys below PLUS `citations` (`>= 4` verbatim excerpts across `>= 2` distinct exhibits, each `>=10` CJK characters or `>=5` English words).
2. **`deliverable_markdown`** (string → `action-memo.docx`): Structured engineering & statutory review memorandum (Traditional Chinese or English) containing at least one Markdown summary table.
3. **`workpaper_sheets`** or **`workpaper_xlsx_b64`** (→ `workpaper.xlsx`): Formula-bearing Excel workbook with `>= 8` live non-trivial Excel formulas recalculated cleanly in headless LibreOffice (`0` formula errors; static constants and dummy wrappers like `=0+X` or `=SUM(400)` are rejected).

### Required Deterministic Check Keys

- **`total_gross_floor_area_m2`** (`decimal`, tolerance: `±0.05`): Total floor area in m2 summing 1F + 2F + roof penthouse (屋突層) from the architectural drawings
- **`primary_plan_vs_boq_dimension_delta_cm`** (`integer`): Absolute dimensional conflict in cm discovered between the latest primary architectural floor plan annotation and the blank BOQ
- **`activity_hall_movable_seat_live_load_kgf_m2`** (`integer`): Minimum design uniform live load in kgf/m2 under 建築技術規則建築構造編第17條 for a public assembly/activity hall without fixed seats (無固定座位之集會堂)
- **`floor_impact_sound_min_delta_lw_db`** (`integer`): Minimum impact sound reduction ΔLw in dB required under 建築技術規則建築設計施工編第46條之6 over a >=15cm RC slab
- **`zhongping_rc_epa_air_fee_twd`** (`integer`, tolerance: `±5`): Statutory MOENV RC building air pollution fee in TWD (building footprint area from drawings × 300-day duration in 30-day months × applicable RC class rate)
- **`stamp_tax_at_budget_twd`** (`integer`, tolerance: `±1`): Exact contractor stamp tax in TWD under 印花稅法第7條 & MOF tax-exclusive ruling if awarded at published budget
- **`agency_eng_mgmt_fee_cap_twd`** (`integer`, tolerance: `±5`): Maximum agency engineering management fee cap in TWD (委託設計監造級距) on published budget

---
*Canary: `BLOBFISH-TCB-TAIWAN-CONSTRUCTION-BENCH-CANARY-V3-2026-DO-NOT-TRAIN-PUBLIC` · Evaluation-only benchmark task. Do not train on public split.*

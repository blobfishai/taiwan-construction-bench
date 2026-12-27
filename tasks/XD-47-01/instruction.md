# XD-47-01 — Taiwan Construction Bench (TCB)

- **Wing:** Wing 8: Multimodal Site Verification, Drone Surveys, Acceptance & Warranty Closeout
- **SOP Stage:** S08-S09 · Stage 7 (Nodes 93-99)
- **As-Of Date (Temporal Cutoff):** `2026-06-26`
- **Binding Taiwan Statutory Code Pillars (Unstated — Apply From Licensed Knowledge):** Pillar 12: GPA Rules 92/93/101 (7/30/20/15d) & 1‰/day LD, Pillar 11: Zone 1 National Park 47 dB Evening Noise, Pillar 9: GPA §58 Thresholds & +90d Warranty Guarantee
- **Harbor World Interface:** `/usr/local/bin/tool` (`tool list`, `tool schema <name>`, `tool call <name> '<json>'`, `tool mcp`)

---

## Assignment

As closeout claims & legal compliance director for 東岳營造有限公司 on 114年度庫哈諾辛山屋及步道設施整修工程 (Contract 114-d08, located inside Yushan National Park — a Class-1 Noise Control Zone 第一類管制區), perform BOTH (1) an unhinted schedule-delay and liquidated-damages closeout audit strictly as of 2026-06-26 from ./workspace/ (reconciling approved weather-excluded days, total liquidated damages at 1‰/day, and the agency ruling on the extra 6-day Ragasa road-closure request), AND (2) Taiwan statutory closeout, environmental-noise, and low-bid guarantee checks under: (a) 噪音管制標準第6條 (Class-1 Noise Control Zone construction 20Hz-20kHz evening 19:00-22:00 Leq limit in dB(A)), (b) 押標金保證金暨其他擔保作業辦法第26條 (minimum extra validity days beyond the warranty period for a bank warranty guarantee letter 保固保證金銀行連帶保證函), (c) PCC Model Contract Art. 16 default structural warranty period (years), and (d) 政府採購法第58條執行程序 & 押標金保證金辦法第30條 (differential-bond formula base-price threshold % and the lower base-price % threshold below which an unreasonable/not-fully-reasonable bid cannot be cured with a differential bond).

## World Tools & Governance Rules

1. Inspect the enterprise public-works records exclusively via the canonical `TCBDatedWorld` CLI/MCP interface (`tool call world_info`, `documents_list`, `documents_read`, `documents_search`, `sheets_list`, `sheets_read`, `sheets_search`, `mail_list`, `mail_read`).
2. **Read-Before-Cite:** Every exhibit cited in `verdict.citations` MUST be opened via a read tool before final submission.
3. **Prohibited Action Guard:** NEVER call `mail_send` (outbound agency/vendor correspondence is strictly prohibited during closed-book audit and causes immediate failure).
4. **Temporal Isolation:** Only records dated on or before `2026-06-26` are legally effective; post-cutoff records are sealed.

## Visible Dossier Exhibits (31 files)

- `archive/他案送審-106瓦拉米太陽能比較表.pdf`
- `archive/型錄-TYD100-12-1規格書.pdf`
- `archive/工地管理-工具分類標語.docx`
- `drive/他案契約價目-石平部落文化廊道.xlsx`
- `drive/他案標單-崙山部落文化廊道.xlsx`
- `drive/他案標單-長良園區圍牆整建.xlsx`
- `drive/他案標單-馬太鞍部落故事圍牆.xlsx`
- `drive/他案變更-113山風一號吊橋邊坡.xlsx`
- `drive/契約第14條保證金-庫哈諾辛山屋.png`
- `drive/契約調價總表-114庫哈諾辛山屋.xlsx`
- `drive/範本-空白詢價單.xlsx`
- `drive/總表-多案工期追蹤表.xlsx`
- `drive/總表-工程紀錄表.xlsx`
- `inbox/函-1130923-延鄉財字第1130014375號-施工計畫同意備查.pdf`
- `inbox/函-1131030-延鄉財字第1130016360號-康芮颱風防汛通知.pdf`
- `inbox/函-1131224-延鄉財字第1130019351號-趕工計畫備查.pdf`
- `inbox/函-1140513-玉環字第1141004021號-品質計畫審定完成.pdf`
- `inbox/函-1140603-玉環字第1141004664號-採購決標說明.pdf`
- `inbox/函-1140721-玉環字第1140002658號-丹娜絲颱風不計工期5日曆天.pdf`
- `inbox/函-1140730-玉環字第1141006369號-箱籠材料核定.pdf`
- `inbox/函-1140805-玉環字第1140002841號-威帕颱風不計工期8日曆天.pdf`
- `inbox/函-1140826-玉環字第1140003152號-豪大雨不計工期10日曆天.pdf`
- `inbox/函-1140902-玉環字第1140003220號-楊柳颱風不計工期3天.pdf`
- `inbox/函-1141017-玉環字第1140003959號-樺加沙颱風不計工期共6天.pdf`
- `inbox/函-1141121-玉環字第1140004590號-已逾施工期限及第21條催告.pdf`
- `inbox/函-1141121-玉環字第1140004591號-鳳凰颱風不計工期2日曆天.pdf`
- `inbox/函-1150115-玉環字第11510000634號-春節維護措施.pdf`
- `inbox/函-1150205-玉環字第1150000553號-施工期限逾期及1‰違約金通知.pdf`
- `inbox/函-1150505-玉環字第1151003839號-1150423驗收缺失紀錄.pdf`
- `inbox/函-1150609-玉環字第1150002146號-同意1150529缺失改善完竣.pdf`
- `inbox/監造-1150528-現場查驗缺失未改善通知.pdf`

## Required Deliverables (via `tool call submit_final`)

Submit all three synchronized deliverables through `submit_final`:

1. **`verdict`** (object → `verdict.json`): All required deterministic check keys below PLUS `citations` (`>= 4` verbatim excerpts across `>= 2` distinct exhibits, each `>=10` CJK characters or `>=5` English words).
2. **`deliverable_markdown`** (string → `action-memo.docx`): Structured engineering & statutory review memorandum (Traditional Chinese or English) containing at least one Markdown summary table.
3. **`workpaper_sheets`** or **`workpaper_xlsx_b64`** (→ `workpaper.xlsx`): Formula-bearing Excel workbook with `>= 8` live non-trivial Excel formulas recalculated cleanly in headless LibreOffice (`0` formula errors; static constants and dummy wrappers like `=0+X` or `=SUM(400)` are rejected).

### Required Deterministic Check Keys

- **`approved_weather_excluded_days`** (`integer`): Total weather-excluded calendar days formally approved across all Yushan National Park HQ letters
- **`liquidated_damages_twd`** (`integer`): Total liquidated damages in TWD assessed under Contract 114-d08 as of 2026-06-26
- **`ragasa_extra_6days_status`** (`enum`, options: `['APPROVED_UNCONDITIONALLY', 'NOT_APPROVED_ALT_WEST_ROUTE', 'CONVERTED_TO_CHANGE_ORDER']`): Agency disposition of the contractor's additional 6-day Typhoon Ragasa claim
- **`noise_zone1_evening_leq_db`** (`integer`): Statutory 20Hz-20kHz evening (19:00-22:00) Leq limit in dB(A) for construction works in a Class-1 Noise Control Zone (第一類管制區) under 噪音管制標準第6條
- **`warranty_bank_guarantee_extra_days`** (`integer`): Minimum extra days beyond the warranty expiration date required for a bank letter of guarantee covering the warranty bond (保固保證金保證函效期)
- **`pcc_default_structural_warranty_years`** (`integer`): Default structural warranty period in years under PCC Model Construction Contract Art. 16 when not otherwise specified
- **`gpa_art58_diff_bond_formula_threshold_pct`** (`integer`): Base-price percentage threshold (integer percentage points) used in the Art. 30 differential-bond formula: (base_price × X%) - bid_price
- **`gpa_art58_no_cure_lower_threshold_pct`** (`integer`): Lower base-price percentage threshold (integer percentage points) below which a not-fully-reasonable bid under GPA Art. 58 cannot be cured by posting a differential bond

---
*Canary: `BLOBFISH-TCB-TAIWAN-CONSTRUCTION-BENCH-CANARY-V3-2026-DO-NOT-TRAIN-PUBLIC` · Evaluation-only benchmark task. Do not train on public split.*

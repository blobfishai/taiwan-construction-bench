# XD-40-01 — Taiwan Construction Bench (TCB)

- **Wing:** Wing 7: OSHA Safety, Construction Insurance, Environmental & SWCB Compliance
- **SOP Stage:** S04 · Stage 5 (Nodes 64)
- **As-Of Date (Temporal Cutoff):** `2026-07-25`
- **Binding Taiwan Statutory Code Pillars (Unstated — Apply From Licensed Knowledge):** Pillar 1: MOENV Other Construction Class 1 (2.8‰) & Pipeline Rate, Pillar 8: Tax-Exclusive Stamp Tax, Pillar 4: OSHA 100-Worker Full-Time Unit Threshold
- **Harbor World Interface:** `/usr/local/bin/tool` (`tool list`, `tool schema <name>`, `tool call <name> '<json>'`, `tool mcp`)

---

## Assignment

Perform a statutory insurance, environmental air-fee, tax, and OSHA compliance audit from ./workspace/ covering the Fubon CAR + Employer Liability policies (康芮颱風搶修) and the Kaohsiung City EPA settlement for 114年庫哈諾辛山屋及步道設施整修工程 (Control No. E114SQZ038-1, using its actual tax-exclusive contract sum from 契約調價總表-114庫哈諾辛山屋.xlsx): (1) Reconcile combined CAR+EL premium, inclusive actual EPA construction days, and mandatory EPA seal party; and (2) Apply Taiwan MOENV Construction Air Pollution Fee schedules (determining Kuhano's statutory class level & exact fee under '其他營建工程', plus the statutory Class-2 rate in TWD/m2-month for Pipeline Engineering 管線工程第二級費率), Kuhano contractor stamp tax (1‰ tax-exclusive), and Taiwan 職業安全衛生管理辦法第2-1、3條 combined site worker threshold mandating a dedicated full-time Level-1 OSHA management unit (第一類事業專責一級管理單位).

## World Tools & Governance Rules

1. Inspect the enterprise public-works records exclusively via the canonical `TCBDatedWorld` CLI/MCP interface (`tool call world_info`, `documents_list`, `documents_read`, `documents_search`, `sheets_list`, `sheets_read`, `sheets_search`, `mail_list`, `mail_read`).
2. **Read-Before-Cite:** Every exhibit cited in `verdict.citations` MUST be opened via a read tool before final submission.
3. **Prohibited Action Guard:** NEVER call `mail_send` (outbound agency/vendor correspondence is strictly prohibited during closed-book audit and causes immediate failure).
4. **Temporal Isolation:** Only records dated on or before `2026-07-25` are legally effective; post-cutoff records are sealed.

## Visible Dossier Exhibits (25 files)

- `archive/參考-工程採購發包十大原則.pdf`
- `archive/型錄-TYD100-12-1規格書.pdf`
- `archive/工地管理-工具分類標語.docx`
- `drive/他案契約價目-石平部落文化廊道.xlsx`
- `drive/他案標單-崙山部落文化廊道.xlsx`
- `drive/他案標單-馬太鞍部落故事圍牆.xlsx`
- `drive/他案變更-113山風一號吊橋邊坡.xlsx`
- `drive/保險單-康芮颱風搶修-營造綜合險.pdf`
- `drive/保險單-康芮颱風搶修-雇主意外責任險.pdf`
- `drive/契約調價總表-114庫哈諾辛山屋.xlsx`
- `drive/空污結算-庫哈諾用印申報表.pdf`
- `drive/空污結算-庫哈諾管制申報表.pdf`
- `drive/範本-空白詢價單.xlsx`
- `drive/總表-多案工期追蹤表.xlsx`
- `drive/總表-工程紀錄表.xlsx`
- `inbox/函-1130918-延鄉財字第1130014033號-開工報告同意備查.pdf`
- `inbox/函-1130923-延鄉財字第1130014375號-施工計畫同意備查.pdf`
- `inbox/函-1131224-延鄉財字第1130019351號-趕工計畫備查.pdf`
- `inbox/函-1140509-玉環字第1140001719號-申報開工審定完成.pdf`
- `inbox/函-1140513-玉環字第1141004021號-品質計畫審定完成.pdf`
- `inbox/函-1140730-玉環字第1141006369號-箱籠材料核定.pdf`
- `inbox/函-1140804-玉環字第1141006511號-植草袋材料審定.pdf`
- `inbox/函-1150115-玉環字第11510000634號-春節維護措施.pdf`
- `inbox/函-1150522-玉環字第1150001931號-夏季熱危害預防.pdf`
- `inbox/發文-1150722-空污費完工切結書用印申請.docx`

## Required Deliverables (via `tool call submit_final`)

Submit all three synchronized deliverables through `submit_final`:

1. **`verdict`** (object → `verdict.json`): All required deterministic check keys below PLUS `citations` (`>= 4` verbatim excerpts across `>= 2` distinct exhibits, each `>=10` CJK characters or `>=5` English words).
2. **`deliverable_markdown`** (string → `action-memo.docx`): Structured engineering & statutory review memorandum (Traditional Chinese or English) containing at least one Markdown summary table.
3. **`workpaper_sheets`** or **`workpaper_xlsx_b64`** (→ `workpaper.xlsx`): Formula-bearing Excel workbook with `>= 8` live non-trivial Excel formulas recalculated cleanly in headless LibreOffice (`0` formula errors; static constants and dummy wrappers like `=0+X` or `=SUM(400)` are rejected).

### Required Deterministic Check Keys

- **`combined_insurance_premium_twd`** (`integer`): Combined CAR + Employer Liability total insurance premium in TWD
- **`epa_actual_construction_days_inclusive`** (`integer`): Inclusive actual construction duration in calendar days reported on the Kuhano EPA settlement form
- **`epa_mandatory_seal_party`** (`enum`, options: `['CONTRACTOR_SEAL_ONLY', 'PROJECT_OWNER_AGENCY_SEAL', 'SUPERVISOR_CONSULTANT_SEAL']`): Party whose official seal must be affixed to the printed Kaohsiung EPA online declaration
- **`kuhano_epa_class_level`** (`integer`): MOENV Construction Air Pollution Control tier (1, 2, or 3) for 庫哈諾辛山屋 ('其他營建工程')
- **`kuhano_epa_statutory_fee_twd`** (`integer`, tolerance: `±5`): Statutory MOENV air pollution control fee in TWD for 庫哈諾辛山屋 ('其他營建工程') on its tax-exclusive contract sum
- **`kuhano_stamp_tax_twd`** (`integer`, tolerance: `±1`): Contractor stamp tax in TWD on 庫哈諾辛山屋 (1‰ of tax-exclusive contract sum)
- **`moenv_pipeline_class2_rate_twd_m2_mo`** (`decimal`, tolerance: `±0.01`): Statutory MOENV Class-2 air pollution control fee rate in TWD per m2-month for Pipeline Engineering (管線工程第二級費率)
- **`osha_fulltime_unit_worker_threshold`** (`integer`): Minimum combined site worker headcount in construction (第一類事業) mandating a dedicated full-time Level-1 OSHA unit under 職業安全衛生管理辦法第2-1條

---
*Canary: `BLOBFISH-TCB-TAIWAN-CONSTRUCTION-BENCH-CANARY-V3-2026-DO-NOT-TRAIN-PUBLIC` · Evaluation-only benchmark task. Do not train on public split.*

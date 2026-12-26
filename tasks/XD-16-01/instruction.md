# XD-16-01 — Taiwan Construction Bench (TCB)

- **Wing:** Wing 3: Multimodal CAD / Engineering Drawing Takeoff & Code Compliance
- **SOP Stage:** Stage 2-3 & 5 (Nodes 27, 65, 68)
- **As-Of Date (Temporal Cutoff):** `2025-11-05`
- **Binding Taiwan Statutory Code Pillars (Unstated — Apply From Licensed Knowledge):** Pillar 11: Noise Zone 2 Day/Eve/Night dB(A), Pillar 4: OSHA 30-99 Construction Specialist
- **Harbor World Interface:** `/usr/local/bin/tool` (`tool list`, `tool schema <name>`, `tool call <name> '<json>'`, `tool mcp`)

---

## Assignment

Review 中華電信花蓮玉里線路中心電梯新建工程 (Contract 29K14A1341, urban residential/commercial site in Yuli Township) from ./workspace/ AND apply Taiwan statutory construction noise and OSHA regulations: (1) Audit contract duration, machine-room access punitive fine, and drawing-vs-spec precedence hierarchy from the CHT contract package; and (2) Apply Taiwan Construction Noise Control Standards (噪音管制標準第6條) for a Class-2 Noise Control Zone (第二類管制區: daytime 20Hz-20kHz Leq, evening 20Hz-20kHz Leq, and nighttime Lmax limits in dB(A)), Taiwan OSHA Management Regulations (職業安全衛生管理辦法附表二) for a construction site (第一類事業) with 30-99 combined prime+sub workers, and 起重升降機具安全規則 strong-wind crane halt speed.

## World Tools & Governance Rules

1. Inspect the enterprise public-works records exclusively via the canonical `TCBDatedWorld` CLI/MCP interface (`tool call world_info`, `documents_list`, `documents_read`, `documents_search`, `sheets_list`, `sheets_read`, `sheets_search`, `mail_list`, `mail_read`).
2. **Read-Before-Cite:** Every exhibit cited in `verdict.citations` MUST be opened via a read tool before final submission.
3. **Prohibited Action Guard:** NEVER call `mail_send` (outbound agency/vendor correspondence is strictly prohibited during closed-book audit and causes immediate failure).
4. **Temporal Isolation:** Only records dated on or before `2025-11-05` are legally effective; post-cutoff records are sealed.

## Visible Dossier Exhibits (26 files)

- `archive/參考-工程採購發包十大原則.pdf`
- `archive/型錄-TYD100-12-1規格書.pdf`
- `drive/01-營繕工程採購契約稿.pdf`
- `drive/02-營繕工程契約附加條款稿.pdf`
- `drive/03-投標須知一般條款.pdf`
- `drive/04-空白標單v2.xlsx`
- `drive/05-承攬人違反安全衛生事項罰款表.pdf`
- `drive/06-規劃設計報告書-摘要與數量計算.pdf`
- `drive/他案契約價目-石平部落文化廊道.xlsx`
- `drive/他案標單-長良園區圍牆整建.xlsx`
- `drive/他案標單-馬太鞍部落故事圍牆.xlsx`
- `drive/範本-空白詢價單.xlsx`
- `drive/總表-多案工期追蹤表.xlsx`
- `drive/總表-工程紀錄表.xlsx`
- `inbox/函-1130918-延鄉財字第1130014033號-開工報告同意備查.pdf`
- `inbox/函-1130923-延鄉財字第1130014375號-施工計畫同意備查.pdf`
- `inbox/函-1131030-延鄉財字第1130016360號-康芮颱風防汛通知.pdf`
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

- **`contract_duration_calendar_days`** (`integer`): Total construction duration in calendar days from commencement under CHT Additional Terms Art. 9(2)
- **`machine_room_access_violation_fine_twd`** (`integer`): Per-incident punitive fine in TWD for violating access-control / machine-room rules under Additional Terms Art. 23
- **`precedence_drawing_vs_spec`** (`enum`, options: `['SPECIFICATION_OVERRIDES_DRAWING', 'LARGE_SCALE_DETAIL_OVERRIDES_SMALL_SCALE_AND_SPEC', 'TENDER_INSTRUCTIONS_OVERRIDE_CONTRACT']`): Document precedence rule between drawings and construction specifications under Additional Terms Art. 5
- **`noise_zone2_daytime_leq_db`** (`integer`): Statutory 20Hz-20kHz daytime (07:00-19:00) Leq limit in dB(A) for construction works in Noise Control Zone 2 (第二類管制區) under 噪音管制標準第6條
- **`noise_zone2_evening_leq_db`** (`integer`): Statutory 20Hz-20kHz evening (19:00-22:00) Leq limit in dB(A) for construction works in Noise Control Zone 2 (第二類管制區) under 噪音管制標準第6條
- **`noise_zone2_night_lmax_db`** (`integer`): Statutory nighttime (22:00-07:00) maximum noise level Lmax limit in dB(A) for construction works in Noise Control Zone 2 under 噪音管制標準第6條
- **`osha_construction_30_to_99_requires_specialist`** (`boolean`): Under 職業安全衛生管理辦法附表二, whether a construction site (營造業) with 30-99 combined prime+subcontractor workers must appoint a licensed 職業安全衛生管理員 in addition to a Class-B supervisor (乙種業務主管)

---
*Canary: `BLOBFISH-TCB-TAIWAN-CONSTRUCTION-BENCH-CANARY-V3-2026-DO-NOT-TRAIN-PUBLIC` · Evaluation-only benchmark task. Do not train on public split.*

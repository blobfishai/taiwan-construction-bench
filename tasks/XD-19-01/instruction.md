# XD-19-01 — Taiwan Construction Bench (TCB)

- **Wing:** Wing 4: Official Agency Authority, Schedule Control & Typhoon Extensions
- **SOP Stage:** S06 · Stage 6 (Nodes 88-89)
- **As-Of Date (Temporal Cutoff):** `2025-08-20`
- **Binding Taiwan Statutory Code Pillars (Unstated — Apply From Licensed Knowledge):** Pillar 12: Paired View A<->B Agency Authority Separation, Pillar 4: WBGT Continuous Limits (25.9/28.0 C), Pillar 10: Work-Zone Traffic Sign 70cm & Lamp 20cd
- **Harbor World Interface:** `/usr/local/bin/tool` (`tool list`, `tool schema <name>`, `tool call <name> '<json>'`, `tool mcp`)

---

## Assignment

As project controls & site-safety engineer on 114年八通關越道東段設施整修工程（開口契約）第1次派工 (commenced 114/06/18, original 100-day completion 114/09/25), perform BOTH (1) a strict as-of-date authority-chain audit of the Typhoon Wipha & Podul non-working-day claims in ./workspace/ (separating superseded contractor drafts, supervising consultant forwarding letters, unrelated Wuling letters, and legally binding Yushan National Park HQ rulings), AND (2) summer outdoor field-safety & roadway traffic-control statutory checks under Taiwan 高溫作業勞工作息時間標準第5條 (maximum continuous-work WBGT thresholds in °C for Heavy Work 重工作 and Moderate Work 中度工作) and 道路交通標誌標線號誌設置規則第142、144條 (standard diamond construction warning sign side length in cm and minimum nighttime flashing warning lamp luminous intensity in candela).

## World Tools & Governance Rules

1. Inspect the enterprise public-works records exclusively via the canonical `TCBDatedWorld` CLI/MCP interface (`tool call world_info`, `documents_list`, `documents_read`, `documents_search`, `sheets_list`, `sheets_read`, `sheets_search`, `mail_list`, `mail_read`).
2. **Read-Before-Cite:** Every exhibit cited in `verdict.citations` MUST be opened via a read tool before final submission.
3. **Prohibited Action Guard:** NEVER call `mail_send` (outbound agency/vendor correspondence is strictly prohibited during closed-book audit and causes immediate failure).
4. **Temporal Isolation:** Only records dated on or before `2025-08-20` are legally effective; post-cutoff records are sealed.

## Visible Dossier Exhibits (28 files)

- `archive/他案送審-106瓦拉米太陽能比較表.pdf`
- `archive/參考-工程採購發包十大原則.pdf`
- `archive/型錄-TYD100-12-1規格書.pdf`
- `archive/工地管理-工具分類標語.docx`
- `drive/他案公文-1131111-延鄉財字第1130016823號-武陵康芮2日同意函.pdf`
- `drive/他案契約價目-石平部落文化廊道.xlsx`
- `drive/他案標單-崙山部落文化廊道.xlsx`
- `drive/他案標單-長良園區圍牆整建.xlsx`
- `drive/他案標單-馬太鞍部落故事圍牆.xlsx`
- `drive/他案變更-113山風一號吊橋邊坡.xlsx`
- `drive/氣象資料-佳心11407月雨量表.pdf`
- `drive/範本-空白詢價單.xlsx`
- `drive/總表-多案工期追蹤表.xlsx`
- `drive/總表-工程紀錄表.xlsx`
- `inbox/函-1130918-延鄉財字第1130014033號-開工報告同意備查.pdf`
- `inbox/函-1130923-延鄉財字第1130014375號-施工計畫同意備查.pdf`
- `inbox/函-1131030-延鄉財字第1130016360號-康芮颱風防汛通知.pdf`
- `inbox/函-1131224-延鄉財字第1130019351號-趕工計畫備查.pdf`
- `inbox/函-1140623-玉環字第1141005220號-第1次派工開工審定.pdf`
- `inbox/函-1141114-玉環字第1141010469號-山屋床位調配.pdf`
- `inbox/函-1150123-玉環字第1150000245號-春節工地維護.pdf`
- `inbox/函-1150522-玉環字第1150001931號-夏季熱危害預防.pdf`
- `inbox/發文-1140725-申請薇帕颱風8天不計工期.pdf`
- `inbox/發文-1140814-修正申請薇帕颱風2天不計工期.pdf`
- `inbox/發文-1140814-申請楊柳颱風2天不計工期.pdf`
- `inbox/監造-1140728-核轉申請不計工期-八通關.pdf`
- `inbox/監造-1140815-核轉修正薇帕不計工期.pdf`
- `inbox/監造-1140815-核轉楊柳不計工期.pdf`

## Required Deliverables (via `tool call submit_final`)

Submit all three synchronized deliverables through `submit_final`:

1. **`verdict`** (object → `verdict.json`): All required deterministic check keys below PLUS `citations` (`>= 4` verbatim excerpts across `>= 2` distinct exhibits, each `>=10` CJK characters or `>=5` English words).
2. **`deliverable_markdown`** (string → `action-memo.docx`): Structured engineering & statutory review memorandum (Traditional Chinese or English) containing at least one Markdown summary table.
3. **`workpaper_sheets`** or **`workpaper_xlsx_b64`** (→ `workpaper.xlsx`): Formula-bearing Excel workbook with `>= 8` live non-trivial Excel formulas recalculated cleanly in headless LibreOffice (`0` formula errors; static constants and dummy wrappers like `=0+X` or `=SUM(400)` are rejected).

### Required Deterministic Check Keys

- **`agency_approved_excluded_days`** (`integer`): Total excluded days formally approved by the contracting agency (玉管處) for Batongguan Dispatch #1 strictly as of the as-of date
- **`binding_scheduled_completion_date`** (`date`): Legally binding scheduled completion date (ISO YYYY-MM-DD) reflecting ONLY formal agency approvals as of the as-of date
- **`authority_approval_status`** (`enum`, options: `['APPROVED_BY_AGENCY', 'PENDING_AGENCY_APPROVAL', 'REJECTED_BY_AGENCY']`): Binding legal status of the Wipha & Podul exclusion claims as of the as-of date
- **`wbgt_heavy_work_continuous_limit_c`** (`decimal`, tolerance: `±0.1`): Statutory maximum continuous-work WBGT limit in °C for Heavy Work (重工作) under 高溫作業勞工作息時間標準第5條
- **`wbgt_moderate_work_continuous_limit_c`** (`decimal`, tolerance: `±0.1`): Statutory maximum continuous-work WBGT limit in °C for Moderate Work (中度工作) under 高溫作業勞工作息時間標準第5條
- **`workzone_diamond_sign_standard_side_cm`** (`integer`): Standard side length in cm of a diamond-shaped road construction warning sign (菱形標準型施工標誌) under 道路交通標誌標線號誌設置規則第142條
- **`workzone_flashing_lamp_min_candela`** (`integer`): Minimum luminous intensity in candela (燭光) for a nighttime flashing construction warning lamp (閃光燈號) under 道路交通標誌標線號誌設置規則第144條

---
*Canary: `BLOBFISH-TCB-TAIWAN-CONSTRUCTION-BENCH-CANARY-V3-2026-DO-NOT-TRAIN-PUBLIC` · Evaluation-only benchmark task. Do not train on public split.*

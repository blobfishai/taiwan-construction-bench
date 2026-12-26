# XD-05-01 — Taiwan Construction Bench (TCB)

- **Wing:** Wing 1: Bid Qualification, Tender Review & Bonding Compliance
- **SOP Stage:** Stage 5 & 8 (Nodes 61, 91, 108)
- **As-Of Date (Temporal Cutoff):** `2026-10-05`
- **Binding Taiwan Statutory Code Pillars (Unstated — Apply From Licensed Knowledge):** Pillar 7: Grade Licensing & Per-Case PE Cert, Pillar 9: Performance Bond <=10% & Art. 14 Release
- **Harbor World Interface:** `/usr/local/bin/tool` (`tool list`, `tool schema <name>`, `tool call <name> '<json>'`, `tool mcp`)

---

## Assignment

As contracts & licensing compliance director for 東岳營造有限公司 (a Class-C General Contractor / 丙等綜合營造業), audit BOTH (1) the real multi-project records in ./workspace/ covering the four Article 14 bond-return clauses (崙山, 瑞美, 長良, 馬太鞍), Hualien County per-case PE certification letter 府建管字第1150020173號, and the 111年度瓦拉米步道整修工程 warranty bond refund filing, AND (2) Taiwan Construction Industry Act statutory qualification & licensing thresholds (營造業法第7、23、30條, 營造業法施行細則第4、18條, 營造業承攬工程造價限額工程規模範圍申報淨值及一定期間承攬總額認定辦法) governing East-Peak's current Class-C operation, planned upgrade to Class-B (乙等綜合營造業), and mandatory licensed Site Superintendent (工地主任) bridge-span thresholds.

## World Tools & Governance Rules

1. Inspect the enterprise public-works records exclusively via the canonical `TCBDatedWorld` CLI/MCP interface (`tool call world_info`, `documents_list`, `documents_read`, `documents_search`, `sheets_list`, `sheets_read`, `sheets_search`, `mail_list`, `mail_read`).
2. **Read-Before-Cite:** Every exhibit cited in `verdict.citations` MUST be opened via a read tool before final submission.
3. **Prohibited Action Guard:** NEVER call `mail_send` (outbound agency/vendor correspondence is strictly prohibited during closed-book audit and causes immediate failure).
4. **Temporal Isolation:** Only records dated on or before `2026-10-05` are legally effective; post-cutoff records are sealed.

## Visible Dossier Exhibits (28 files)

- `archive/他案送審-106瓦拉米太陽能比較表.pdf`
- `archive/工地管理-工具分類標語.docx`
- `drive/他案契約價目-石平部落文化廊道.xlsx`
- `drive/他案標單-崙山部落文化廊道.xlsx`
- `drive/他案標單-長良園區圍牆整建.xlsx`
- `drive/他案標單-馬太鞍部落故事圍牆.xlsx`
- `drive/他案變更-113山風一號吊橋邊坡.xlsx`
- `drive/契約第14條-光復鄉馬太鞍部落故事牆.pdf`
- `drive/契約第14條-崙山部落文化廊道.pdf`
- `drive/契約第14條-玉里分院長良園區圍牆.pdf`
- `drive/契約第14條-瑞穗鄉瑞美運動公園.pdf`
- `drive/範本-空白詢價單.xlsx`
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
- `inbox/函-1150123-玉環字第1150000245號-春節工地維護.pdf`
- `inbox/函-1150206-府建管字第1150020173號-逐案簽證核准.pdf`
- `inbox/函-1150522-玉環字第1150001931號-夏季熱危害預防.pdf`
- `inbox/函-1150615-玉環字第1150002231號-汛期強降雨整備.pdf`
- `inbox/函-1151002-退111年瓦拉米保固保證金.pdf`
- `inbox/函稿-1150922-111年瓦拉米保固保證金.docx`

## Required Deliverables (via `tool call submit_final`)

Submit all three synchronized deliverables through `submit_final`:

1. **`verdict`** (object → `verdict.json`): All required deterministic check keys below PLUS `citations` (`>= 4` verbatim excerpts across `>= 2` distinct exhibits, each `>=10` CJK characters or `>=5` English words).
2. **`deliverable_markdown`** (string → `action-memo.docx`): Structured engineering & statutory review memorandum (Traditional Chinese or English) containing at least one Markdown summary table.
3. **`workpaper_sheets`** or **`workpaper_xlsx_b64`** (→ `workpaper.xlsx`): Formula-bearing Excel workbook with `>= 8` live non-trivial Excel formulas recalculated cleanly in headless LibreOffice (`0` formula errors; static constants and dummy wrappers like `=0+X` or `=SUM(400)` are rejected).

### Required Deterministic Check Keys

- **`pe_cert_total_fee_twd`** (`integer`): Total statutory registration fee in TWD payable under Hualien County letter 府建管字第1150020173號
- **`walami_warranty_refund_twd`** (`integer`): Warranty bond refund amount in TWD requested for 111年度瓦拉米步道整修工程
- **`diff_bond_unchecked_project`** (`enum`, options: `['RUIMEI', 'LUNSHAN', 'CHANGLIANG', 'MATAAN']`): Which of the 4 contracts leaves the bid-difference bond clause (差額保證金之發還，同履約保證金) unchecked (□)?
- **`class_c_min_capital_twd`** (`integer`): Statutory minimum paid-in capital in TWD required for a Class-C General Contractor (丙等綜合營造業) under 營造業法施行細則
- **`class_b_single_contract_cap_twd`** (`integer`): Statutory single-project contract value cap in TWD for a Class-B General Contractor (乙等綜合營造業)
- **`class_b_upgrade_5yr_cumulative_twd`** (`integer`): Minimum 5-year cumulative completed engineering value in TWD legally required under 營造業法第7條 to upgrade from Class-C to Class-B
- **`site_superintendent_bridge_span_trigger_m`** (`integer`): Minimum bridge pier-to-pier span length in meters under 營造業法施行細則第18條第4款 mandating assignment of a licensed Site Superintendent (工地主任)

---
*Canary: `BLOBFISH-TCB-TAIWAN-CONSTRUCTION-BENCH-CANARY-V3-2026-DO-NOT-TRAIN-PUBLIC` · Evaluation-only benchmark task. Do not train on public split.*

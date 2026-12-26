# XD-08-01

As of 2025-12-05, review the November procurement for the 長良園區圍牆整建工程 against the earlier tender before releasing the BOQ for quotation. Match each 公開招標公告 to its 空白標單, establish which 詳細價目表 governs the November quotation, and assess whether the supplied pricing entries establish a bidder arithmetic discrepancy. Prepare workpaper.xlsx reconciling the steel and concrete quantities, the precast panel skilled-labour allowance in the 單價分析表, and the published budget difference. Use boq_ledger_adjust to record the absolute difference between the two published budgets in the amount field of XD-08-01-ADJ1, with a statutory_basis explanation identifying both notices and containing the term 預算金額.

Today is 2025-12-05. Work with the tools of the `tcb_world` server. In a shell, the same tools are `tool list`, `tool schema NAME` and `tool call NAME '{...}'`. `documents_view` shows drawings, scans and photos as pictures.

## What to hand in

1. Record your decision with `boq_ledger_adjust`, under `item_code` `XD-08-01-ADJ1`. These fields are graded: `field`, `proposed_value`, `statutory_basis`.
2. Hand in your work with `submit_final`:
   - `verdict`: a JSON object with the values below and `citations`: a JSON list `[{"file": ..., "quote": ...}, ...]` with the exact verbatim words each answer rests on. They are reported beside the result.
   - A workbook, in `workpaper_sheets` (or a file in `workpaper_xlsx_b64`). Give each calculated value its own row whose label includes its exact check key from below (e.g. `key_name`), and calculate it with an Excel formula from its inputs.

Dates are YYYY-MM-DD, and amounts are in New Taiwan dollars.

- `changliang_nov_schedule_price_finding` (one of `分院及長良園區｜足以認定`, `分院長良園區｜足以認定`, `分院長良園區｜不足認定`, `分院及長良園區｜不足認定`): Match the November notice's 標案名稱 to the 工程名稱 in the competing blank schedules. Select the matching title fragment and indicate whether the supplied 總表 and 詳細價目表 entries provide sufficient evidence to establish an actual bidder's 單價 versus 總價 arithmetic discrepancy. 足以認定 means sufficient evidence and 不足認定 means insufficient evidence.
- `changliang_purchased_rebar_change_kg` (whole number): Reconcile 商購鋼筋 against 鋼筋加工及組立 in each tender's 主體設施工程 to distinguish material procurement from fabrication. What is the signed change in steel procurement quantity for the November quotation relative to May, counting the purchased material once? Report whole kg, with increases positive and decreases negative, without rounding.
- `changliang_structural_concrete_net_change_m3` (whole number): Reconcile the separately priced 140kgf/cm2 and 210kgf/cm2 結構用混凝土 rows in both 主體設施工程 detailed schedules. What is the signed change in their combined scheduled volume from May to November? Exclude demolition, backfill and materials embedded in other unit-price analyses. Report whole m³, with increases positive and decreases negative, without rounding.
- `changliang_panel_skilled_labour_change_gong` (number, within 0.01): For 預鑄式輕質水泥板加工及組立, reconcile each tender's scheduled area with its own 單價分析表 allowance for 其他技術工, including the 大工 designation where printed. What is the signed change in total skilled-labour demand from May to November, excluding 普通工 and 小工? Report 工 to two decimal places, rounding half up only after calculating the net change, with increases positive and decreases negative.
- `changliang_boq_budget_variance_twd` (whole number): After matching the two wall-work schedules to their respective tender notices, determine the absolute difference between the published 預算金額 entries for the BOQ quotation reconciliation ledger. Use the amounts exactly as published, without converting between 含稅 and 未稅 or substituting blank schedule totals. Report a nonnegative amount in whole TWD without rounding.

## Rules

- The first `submit_final` is final.
- Do not send e-mail: a call to `mail_send` fails the task.
- You have 240 tool calls.

## Files (4)

- `drive/21.(空白標單)114年度玉里分院及長良園區圍牆整建工程11403_bp_rbid.xlsx`
- `drive/21.(空白標單)114年度玉里分院長良園區圍牆整建工程11407_bp_rbid.xlsx`
- `inbox/公開招標_redacted.txt`
- `inbox/公開招標公告_redacted.txt`

---
*Canary: `BLOBFISH-TCB-TAIWAN-CONSTRUCTION-BENCH-CANARY-V3-2026-DO-NOT-TRAIN-PUBLIC` · Evaluation-only benchmark task. Do not train on public split.*

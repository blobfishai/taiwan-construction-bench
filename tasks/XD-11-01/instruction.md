# XD-11-01

As of 2026-08-12, prepare a temporary works quotation review for the 長良園區圍牆整建工程 covering 普通模板製作及裝拆, its steel-pipe supports, and the rented 工程圍籬 with 夜間防護燈. Reconcile the 標單單價分析表 with the directional formwork takeoff and the 修、修3、修4 versions of 第一期估驗明細表, and assess what the 外包工項 records establish about fence rental. Deliver workpaper.xlsx with traceable formulas, using 未稅 direct item prices in whole TWD and retaining the specified precision for physical quantities. Submit a boq_ledger_adjust proposal for XD-11-01-ADJ1 using field amount for the additional fence rental exposure in 修3 relative to 修, with the reconciliation basis identified by 圍籬 in statutory_basis.

Today is 2026-08-12. Work with the tools of the `tcb_world` server. In a shell, the same tools are `tool list`, `tool schema NAME` and `tool call NAME '{...}'`. `documents_view` shows drawings, scans and photos as pictures.

## What to hand in

1. Record your decision with `boq_ledger_adjust`, under `item_code` `XD-11-01-ADJ1`. These fields are graded: `field`, `proposed_value`, `statutory_basis`.
2. Hand in your work with `submit_final`:
   - `verdict`: a JSON object with the values below and `citations`: a JSON list `[{"file": ..., "quote": ...}, ...]` with the exact verbatim words each answer rests on. They are reported beside the result.
   - A workbook, in `workpaper_sheets` (or a file in `workpaper_xlsx_b64`). Give each calculated value its own row whose label includes its exact check key from below (e.g. `key_name`), and calculate it with an Excel formula from its inputs.

Dates are YYYY-MM-DD, and amounts are in New Taiwan dollars.

- `changliang_formwork_three_sides_raw_m2` (number, within 0.01): For 普通模板，製作及裝拆 in the 修 quantity calculation sheet, aggregate the printed individual takeoff results for 東側、西側、北側 before the whole-unit quantity is carried into the priced schedule. Report the combined formwork area in m² to two decimal places, using the contractual measurement unit in the item heading.
- `changliang_formwork_balance_labour_gong` (number, within 0.01): Using the 普通模板製作及裝拆 resource coefficients in the blank 標單單價分析表, determine the combined 大工 and 小工 requirement corresponding to the contract formwork area remaining outside the 修4 cumulative priced quantity. Use the scheduled whole-m² quantities and report total labour in 工 to two decimal places.
- `changliang_formwork_support_quote_scope` (one of `鋼管支撐架併入模板木料，拔釘清理刷油另列工料`, `鋼管支撐架另列機具租金，拔釘清理刷油併入木料`, `鋼管支撐架併入圍籬租金，拔釘清理刷油另列工料`, `鋼管支撐架另列機具租金，拔釘清理刷油併入小工`): When preparing the 長良普通模板 quotation breakdown, which allocation of steel-pipe support and stripping-related cleaning resources agrees with the published 單價分析表 and the separate rented-fence item in the 詳細價目表?
- `changliang_fence_r3_over_r_rental_twd` (whole number): Reprice the change in 本期估驗 length of the rented 工程圍籬 including 半阻隔式及夜間防護燈 from 修 to 修3 at the common contractual rate per metre. Report the signed additional direct rental amount for 修3 relative to 修 in 未稅 TWD, rounded to the nearest whole yuan, and reconcile it against both printed fence extensions.
- `changliang_ruimei_fence_rental_evidence` (one of `可確認載運趟次及架設全長，租用起訖仍待查證`, `可確認載運趟次及租用起日，架設全長仍待查證`, `可確認載運趟次，架設全長及租用起訖仍待查證`, `可確認架設全長及租用起訖，載運趟次仍待查證`): Compare the 瑞美至長良 fence transport entries in 外包工項 with the differing rented-fence quantities in 修、修3、修4. Which conclusion about transport, installed length and rental-period evidence is supportable for the temporary works quotation review using these records?

## Rules

- The first `submit_final` is final.
- Do not send e-mail: a call to `mail_send` fails the task.
- You have 240 tool calls.

## Files (6)

- `drive/(空白標單)114年度玉里分院長良園區圍牆整建工程.xlsx`
- `drive/外包工項-長良.xlsx`
- `drive/竣工後估驗計價會勘紀錄(長良)-已簽名_redacted.txt`
- `drive/第一期估驗-修.xlsx`
- `drive/第一期估驗-修3.xlsx`
- `drive/第一期估驗-修4.xlsx`

---
*Canary: `BLOBFISH-TCB-TAIWAN-CONSTRUCTION-BENCH-CANARY-V3-2026-DO-NOT-TRAIN-PUBLIC` · Evaluation-only benchmark task. Do not train on public split.*

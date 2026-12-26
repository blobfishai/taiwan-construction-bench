# XD-26-01

As of 2023-08-14, you are auditing the Period 1 progress payment package (第1期估驗計價) for the 112年八通關越道東段設施整修工程 (Contract 112-d10, NT$7,880,000 tax-inclusive) submitted by the contractor on 2023-07-28 and forwarded with the supervisor's stamped estimate sheet (工程估驗單) and estimate report (估驗報告) on 2023-07-31. Reconcile the contractor's submitted payment sheet, the supervisor's stamped estimate sheet and report, the 2023-07-28 site daily log (施工日誌), and the applicable Taiwan business-tax statute to produce your Period 1 audit workpaper (`workpaper.xlsx`) covering the direct-work additions, VAT calculation variance, post-retention net payable difference, statutory tax-exclusive sales base, and site-log quantity overclaim. Record one BOQ ledger adjustment entry (`item_code`: `XD-26-01-ADJ1`, `field`: `amount`) reflecting the supervisor's Period 1 VAT overstatement (`batong_p1_supervisor_vat_excess_twd`) with the corresponding business-tax statutory/contract basis.

Today is 2023-08-14. Work with the tools of the `tcb_world` server. In a shell, the same tools are `tool list`, `tool schema NAME` and `tool call NAME '{...}'`. `documents_view` shows drawings, scans and photos as pictures.

## What to hand in

1. Record your decision with `boq_ledger_adjust`, under `item_code` `XD-26-01-ADJ1`. These fields are graded: `field`, `proposed_value`, `statutory_basis`.
2. Hand in your work with `submit_final`:
   - `verdict`: a JSON object with the values below and `citations`: a JSON list `[{"file": ..., "quote": ...}, ...]` with the exact verbatim words each answer rests on. They are reported beside the result.
   - A workbook, in `workpaper_sheets` (or a file in `workpaper_xlsx_b64`). Give each calculated value its own row whose label includes its exact check key from below (e.g. `key_name`), and calculate it with an Excel formula from its inputs.

Dates are YYYY-MM-DD, and amounts are in New Taiwan dollars.

- `batong_p1_walami_added_direct_twd` (whole number): Combined pre-tax direct-work amount (未稅, in integer TWD) added by the supervisor on items 4.2 (14K瓦拉米山屋兩側地坪補縫) and 4.3 (14K瓦拉米山屋後側石板平台改善) in the stamped Period 1 estimate sheet relative to the contractor's Period 1 estimate sheet.
- `batong_p1_supervisor_vat_excess_twd` (whole number): Difference (in integer TWD) by which the business tax (陸 營業稅) entered on the supervisor's stamped Period 1 estimate sheet exceeds 5% of the supervisor's own pre-tax subtotal (壹至伍 合計).
- `batong_p1_net_payable_variance_twd` (whole number): Difference (含稅, in integer TWD) between the Period 1 net payable after 5% retention (應核發款額) on the supervisor's stamped payment form and the Period 1 net payable after 5% retention on the contractor's submitted payment form.
- `batong_p1_supervisor_statutory_pretax_twd` (whole number): Statutory tax-exclusive sales base (未稅銷售額, in TWD rounded half up to the nearest integer) corresponding to the supervisor's stamped Period 1 gross estimate amount (含稅) under Taiwan's Value-Added and Non-Value-Added Business Tax Act and Enforcement Rules.
- `batong_p1_site_log_overclaim_item` (one of `item_4_10_walami_transport_meals`, `item_4_2_walami_floor_patching`, `item_4_3_walami_slate_platform`, `item_2_5_nanan_corridor_waterproof`): Identify the sole work item whose Period 1 billed quantity on the estimate sheets exceeds the cumulative completed quantity (累計完成數量) recorded in the 2023-07-28 site daily log (施工日誌).

## Rules

- The first `submit_final` is final.
- Do not send e-mail: a call to `mail_send` fails the task.
- You have 240 tool calls.

## Files (8)

- `drive/01工程採購契約1120411-f1.docx`
- `drive/檢查-112八通關越道東段1120728施工日誌 (標示黃色部分是比估驗單數量還少.pdf`
- `drive/法規/法規-營業稅.txt`
- `drive/郭建所字第112132號-第一次估驗計價_redacted.txt`
- `drive/附件-112132-112年八通關第1次估驗單-1120731(已審查用印_redacted.txt`
- `drive/附件-112132工程估驗報告-112年八通關-第1次估驗(已審查用印1_redacted.txt`
- `inbox/1120728-1120728001檢送第1次估驗申請.docx`
- `inbox/112年八通關第1次估驗單-1120728.xlsx`

---
*Canary: `BLOBFISH-TCB-TAIWAN-CONSTRUCTION-BENCH-CANARY-V3-2026-DO-NOT-TRAIN-PUBLIC` · Evaluation-only benchmark task. Do not train on public split.*

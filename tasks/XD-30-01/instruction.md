# XD-30-01

As of 2026-06-30, you are conducting a subcontractor and material-supplier payment audit for 東岳營造有限公司 on the 114年度玉里分院長良園區圍牆整建工程 (Contract YL1141029C). Reconcile 彰浤企業有限公司's stamped 2026/06/29 quotation (客戶報價單 No. 202606290005), its 2026/06/30 sales slip (銷貨單 No. 202606300012, 發票號碼 BR32799685), and the prime contract's Period 1 progress valuation breakdown (第一期估驗計價單／估驗明細表) in workpaper.xlsx to verify the freight adjustment, tax-inclusive payable amount, and remaining prime BOQ budget headroom for site fencing. Record the verified tax-inclusive payable adjustment in the BOQ ledger using boq_ledger_adjust for item_code XD-30-01-ADJ1 (field "amount"), citing the 銷貨單 basis in statutory_basis.

Today is 2026-06-30. Work with the tools of the `tcb_world` server. In a shell, the same tools are `tool list`, `tool schema NAME` and `tool call NAME '{...}'`. `documents_view` shows drawings, scans and photos as pictures.

## What to hand in

1. Record your decision with `boq_ledger_adjust`, under `item_code` `XD-30-01-ADJ1`. These fields are graded: `field`, `proposed_value`, `statutory_basis`.
2. Hand in your work with `submit_final`:
   - `verdict`: a JSON object with the values below and `citations`: a JSON list `[{"file": ..., "quote": ...}, ...]` with the exact verbatim words each answer rests on. They are reported beside the result.
   - A workbook, in `workpaper_sheets` (or a file in `workpaper_xlsx_b64`). Give each calculated value its own row whose label includes its exact check key from below (e.g. `key_name`), and calculate it with an Excel formula from its inputs.

Dates are YYYY-MM-DD, and amounts are in New Taiwan dollars.

- `changhong_fence_freight_reduction_pretax_twd` (whole number): Pre-tax freight reduction (未稅運費減幅, in TWD) between the originally printed freight unit price on 彰浤企業有限公司's 2026/06/29 quotation (客戶報價單 No. 202606290005) and the billed freight amount on the 2026/06/30 sales slip (銷貨單 No. 202606300012).
- `changhong_fence_incl_tax_saving_twd` (whole number): Tax-inclusive total reduction (含稅總額減幅, in TWD) from 彰浤企業有限公司's original printed quotation (printed 合計金額 plus printed 營業稅 on 客戶報價單 No. 202606290005) to the final tax-inclusive billed total (銷貨總額, 含稅) on the 2026/06/30 sales slip (銷貨單 No. 202606300012).
- `changhong_fence_verified_payable_incl_tax_twd` (whole number): Verified tax-inclusive payable amount (核定含稅應付金額, in TWD) to 彰浤企業有限公司 for the 300 sets of 乙種圍籬+石墩, revised freight, and 5% sales tax (營業稅) per the stamped quotation and 2026/06/30 sales slip (銷貨單 No. 202606300012).
- `changliang_prime_fence_boq_headroom_pretax_twd` (whole number): Remaining pre-tax contract budget headroom (未稅剩餘預算空間, in TWD) on prime BOQ item 二-6 (工程圍籬（含半阻隔式及夜問防護燈）（租用 in 第一期估驗明細表) after deducting both its Period 1 cumulative valuation amount (累計估驗金額, 未稅) and 彰浤企業有限公司's confirmed pre-tax sales slip subtotal (合計金額, 未稅).
- `changhong_fence_pay_voucher_disposition` (one of `approve_at_revised_sales_slip_total`, `pay_original_printed_quote_total`, `hold_full_payment_pending_reissue`, `reject_claim_for_missing_delivery`): Payment audit disposition for 彰浤企業有限公司's site fence and freight billing as of 2026-06-30, after reconciling the stamped 2026/06/29 quotation against the 2026/06/30 sales slip (銷貨單, 發票號碼 BR32799685).

## Rules

- The first `submit_final` is final.
- Do not send e-mail: a call to `mail_send` fails the task.
- You have 240 tool calls.

## Files (4)

- `drive/02.投標須知_redacted.txt`
- `drive/1150630-彰浤-報價單回傳-用印_redacted.txt`
- `drive/1150630-長良-第一期估驗單_redacted.txt`
- `drive/S__13000723_redacted.txt`

---
*Canary: `BLOBFISH-TCB-TAIWAN-CONSTRUCTION-BENCH-CANARY-V3-2026-DO-NOT-TRAIN-PUBLIC` · Evaluation-only benchmark task. Do not train on public split.*

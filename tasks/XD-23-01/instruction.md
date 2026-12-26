# XD-23-01

As of 2026-10-08, prepare workpaper.xlsx for the contractor’s final-payment review of the 長良園區圍牆整建工程, reconciling the August 估驗款預扣 notice against the October 更正後工程結算驗收證明書 and the July 工程查核 notice. Audit the effective daily 逾期違約金 rate, reconstruct the settlement-based charge, and reconcile the corrected 其他違約金 with the documented payment history. Distinguish the certificate-level adjustment from the cash adjustment attributable to these penalties and identify what the available contract extracts establish about the overdue-penalty ceiling. Submit an RFI using XD-23-01-RFI1 with 逾期違約金 in the subject, requesting confirmation of the governing daily rate, applicable ceiling and final-payment reconciliation with supporting calculations.

Today is 2026-10-08. Work with the tools of the `tcb_world` server. In a shell, the same tools are `tool list`, `tool schema NAME` and `tool call NAME '{...}'`. `documents_view` shows drawings, scans and photos as pictures.

## What to hand in

1. Record your decision with `rfi_submit`, under `rfi_id` `XD-23-01-RFI1`. These fields are graded: `subject`.
2. Hand in your work with `submit_final`:
   - `verdict`: a JSON object with the values below and `citations`: a JSON list `[{"file": ..., "quote": ...}, ...]` with the exact verbatim words each answer rests on. They are reported beside the result.
   - A workbook, in `workpaper_sheets` (or a file in `workpaper_xlsx_b64`). Give each calculated value its own row whose label includes its exact check key from below (e.g. `key_name`), and calculate it with an Excel formula from its inputs.

Dates are YYYY-MM-DD, and amounts are in New Taiwan dollars.

- `changliang_aug_withholding_implied_daily_pct` (number, within 0.0001): What effective daily percentage of the August decision-price base is evidenced by the provisional construction-delay charge and recorded overdue duration? Use the 決標金額 at its stated gross value without any 含稅/未稅 conversion, exclude document-submission penalties, and report percentage points per calendar day rounded to four decimal places.
- `changliang_acceptance_deduction_ld_rebuild` (whole number): Reconstruct the October construction-delay charge using the certificate’s contract amount, acceptance deduction, chargeable duration and the numerical calculation basis demonstrated in the August attachment. Reconcile the resulting base against the written-out 結算總價, excluding other penalties from the base adjustment. Use stated gross amounts without 含稅/未稅 conversion, retain full intermediate precision and round only the final charge to the nearest NT dollar.
- `changliang_april_inspection_other_penalty_rebuild` (whole number): Rebuild the corrected 其他違約金 subtotal from the August non-construction-delay assessment and the April inspection finding identified in the October correction. Select the contractor’s own assessed points and the applicable per-point amount from the July contract extract, distinguishing the supervisor’s assessment and the inspection grade. Report the gross assessed liability before payment credits in whole NT dollars, without 含稅/未稅 conversion or intermediate rounding.
- `changliang_oct_paid_fine_cash_release` (whole number): For reconciliation of the August announced aggregate pre-deduction at its full stated amount, what net credit belongs to the contractor at final payment after recognizing both October certificate penalty categories and the hospital-confirmed direct payment? Show the gross certificate adjustment separately in the workpaper, exclude unrelated acceptance and guarantee deductions, and report the net credit as a positive whole NT-dollar amount or an additional collection as negative. Use face amounts without 含稅/未稅 conversion and round to the nearest dollar.
- `changliang_art17_ceiling_evidence_scope` (one of `art11_ceiling_governs_delay`, `art17_ceiling_expressly_verified`, `delay_ceiling_requires_clarification`, `combined_ceiling_expressly_verified`): Which conclusion about the contractual ceiling for the October construction-delay charge is supported by comparing the August Article 17 calculation extract with the July Article 11 ceiling provision and its cross-reference? Assess the documentary scope of the clauses without importing an external contract template.

## Rules

- The first `submit_final` is final.
- Do not send e-mail: a call to `mail_send` fails the task.
- You have 240 tool calls.

## Files (3)

- `drive/1150727 北總玉醫秘字第1150100511號 115年4月29日工程查核，品質缺失扣4點，罰4000元，請於收到_redacted.txt`
- `drive/1150831 北總玉醫秘字第 1150100561號 逾期違約金將先行自估驗計價款中預扣，尾款正式結算時依實歸還_redacted.txt`
- `drive/1151008 北總玉醫秘字第1150100693號 更正長良驗收證明_redacted.txt`

---
*Canary: `BLOBFISH-TCB-TAIWAN-CONSTRUCTION-BENCH-CANARY-V3-2026-DO-NOT-TRAIN-PUBLIC` · Evaluation-only benchmark task. Do not train on public split.*

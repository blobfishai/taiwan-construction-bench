# XD-06-01

As of 2023-10-12, prepare workpaper.xlsx for the contractor’s review of the 八通關越道東段設施整修工程 change agreement before the supervising architect forwards it to the owner. Reconcile the 第1次變更新增工作項目決標公告 with the combined 第1次及第2次變更契約議定書 and the negotiated budget, then establish the 未稅 change consideration and 印花稅 treatment using the supplied rule sheets. Review whether the original tax provisions remain applicable and submit an RFI to the supervising architect requesting confirmation of the assessment scope and supporting tax documentation within the owner’s seven-day submission process. Use rfi_submit with ID XD-06-01-RFI1 and include 印花稅 in the subject.

Today is 2023-10-12. Work with the tools of the `tcb_world` server. In a shell, the same tools are `tool list`, `tool schema NAME` and `tool call NAME '{...}'`. `documents_view` shows drawings, scans and photos as pictures.

## What to hand in

1. Record your decision with `rfi_submit`, under `rfi_id` `XD-06-01-RFI1`. These fields are graded: `subject`.
2. Hand in your work with `submit_final`:
   - `verdict`: a JSON object with the values below and `citations`: a JSON list `[{"file": ..., "quote": ...}, ...]` with the exact verbatim words each answer rests on. They are reported beside the result.
   - A workbook, in `workpaper_sheets` (or a file in `workpaper_xlsx_b64`). Give each calculated value its own row whose label includes its exact check key from below (e.g. `key_name`), and calculate it with an Excel formula from its inputs.

Dates are YYYY-MM-DD, and amounts are in New Taiwan dollars.

- `batong_two_change_gross_award_reconciliation` (whole number): Reconstruct the combined 含稅 contract adjustment from the negotiated 變更概要表 aggregate additions and deductions, and reconcile it with the agreement. Report the signed difference between that adjustment and the first-change new-item 總決標金額, in whole TWD, with the combined adjustment first. Use the recorded amounts without rounding.
- `batong_typhoon_items_before_tax_adjustments` (whole number): Audit the taxable-price breakdown in the negotiated 變更概要表. Aggregate the direct additions for items 壹.八.8.1 through 壹.八.8.6 and offset the cancelled 南安遊客中心透光遮雨板. Report the signed direct-work subtotal before the separately listed proportional adjustments including 營業稅, in whole TWD without rounding. Exclude the proportional adjustment row from this subtotal.
- `batong_joint_agreement_increment_ex_vat` (whole number): Determine the 未稅 consideration attributable to the combined agreement’s 本次契約變更加價. Verify the 含稅 amount against the original and revised agreement totals and apply the supplied 營業稅 rule to the change amount as a single transaction. Report TWD rounded half up to the nearest whole dollar.
- `batong_oct12_combined_deed_stamp_due` (whole number): Calculate the contractor’s 印花稅 for its own original of the October 12 combined 變更契約議定書 on the incremental 未稅 consideration alone. Use the agreement’s 含稅 change amount and the supplied 營業稅 and 印花稅 sheets. Round the 未稅 consideration half up to whole TWD and discard fractional TWD from the resulting per-instrument stamp duty. Report whole TWD.
- `batong_joint_deed_stamp_clause_continuity` (one of `both_parties_continue`, `contractor_only_continues`, `agency_only_continues`, `both_parties_suspended`): Determine the contractual 印花稅 responsibility for the combined October 12 agreement by reconciling its continuation provision and original-document allocation with the original procurement contract’s Article 1. Select the contractual position supported by these papers, without making a finding about actual payment or statutory exemptions.

## Rules

- The first `submit_final` is final.
- Do not send e-mail: a call to `mail_send` fails the task.
- You have 240 tool calls.

## Files (8)

- `drive/01工程採購契約1120411-f1.docx`
- `drive/1.112八通關-變更設計議定書(1121012_redacted.txt`
- `drive/1121012-1121012001檢送第1次第2次變更契約議定書、第1次第2次變更設計預算書.docx`
- `drive/112八通關-變更設計預算書1121012(第一次+第二次議價後.xlsx`
- `drive/2決標公告_redacted.txt`
- `drive/法規/法規-印花稅.txt`
- `drive/法規/法規-營業稅.txt`
- `inbox/1121011-玉環字第1121009334號函-第1次變更設計新增工作項目限制性招標(112-d10-cc01)決標結_redacted.txt`

---
*Canary: `BLOBFISH-TCB-TAIWAN-CONSTRUCTION-BENCH-CANARY-V3-2026-DO-NOT-TRAIN-PUBLIC` · Evaluation-only benchmark task. Do not train on public split.*

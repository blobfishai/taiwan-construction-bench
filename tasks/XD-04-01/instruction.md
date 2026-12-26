# XD-04-01

As of 2023-09-27, prepare workpaper.xlsx for the procurement review of the 八通關越道東段設施整修工程第1次變更設計新增工作項目議價案. Reconcile the invitation and negotiation record, establish the documentary basis for reviewing the 底價 and 減價, and determine which price relationships can be certified from the available papers. Submit RFI XD-04-01-RFI1 with 議價金額 in the subject requesting the supporting price records needed to complete the award review.

Today is 2023-09-27. Work with the tools of the `tcb_world` server. In a shell, the same tools are `tool list`, `tool schema NAME` and `tool call NAME '{...}'`. `documents_view` shows drawings, scans and photos as pictures.

## What to hand in

1. Record your decision with `rfi_submit`, under `rfi_id` `XD-04-01-RFI1`. These fields are graded: `subject`.
2. Hand in your work with `submit_final`:
   - `verdict`: a JSON object with the values below and `citations`: a JSON list `[{"file": ..., "quote": ...}, ...]` with the exact verbatim words each answer rests on. They are reported beside the result.
   - A workbook, in `workpaper_sheets` (or a file in `workpaper_xlsx_b64`). Give each calculated value its own row whose label includes its exact check key from below (e.g. `key_name`), and calculate it with an Excel formula from its inputs.

Dates are YYYY-MM-DD, and amounts are in New Taiwan dollars.

- `batong_cc01_offer_preparation_calendar_days` (whole number): Calculate the elapsed calendar days available for preparing the first-change negotiated offer between the issuing date of the owner's 議價 invitation and the negotiation date documented in the signed-form record. Exclude the issuing date and include the negotiation date. Report whole calendar days.
- `batong_cc01_base_price_upper_places_twd` (whole number): Reconstruct the monetary subtotal supported by the legible 萬 and 仟 place groups in the first-change negotiation record's closing 底價 declaration. Exclude all positions below 仟 from this subtotal. Report exact whole TWD on the document's stated gross-price basis, without converting between 含稅 and 未稅 or rounding the full price.
- `batong_cc01_pricing_scope_reconciliation` (one of `original_contract_competitive_award`, `first_change_new_work_negotiation`, `first_change_existing_rate_adjustment`, `entire_revised_contract_negotiation`): Reconcile the owner's invitation subject with the negotiation record's 標的名稱及數量摘要 and 議價原則. Which procurement scope should govern the identification of the offer, reduction and base-price figures in this review?
- `batong_cc01_reduction_sequence_audit` (one of `initial_and_first_reduction_verifiable`, `first_and_second_reductions_verifiable`, `all_reduction_amounts_verifiable`, `no_complete_price_pair_verifiable`): Audit the 標價 and successive 減價後之標價 fields against the negotiation narrative. Which sequence of consecutive monetary offers can be substantiated sufficiently to calculate an exact reduction in whole TWD on the same recorded price basis, without a 含稅 or 未稅 conversion?
- `batong_cc01_price_relationship_certification` (one of `certify_negotiated_price_below_base`, `certify_negotiated_price_equal_base`, `certify_negotiated_price_above_base`, `defer_price_relationship_certification`): Compare the 議定金額 field, the 議價過程 narrative and the closing 底價 declaration. Which disposition is supported for certifying the negotiated total's relationship to the base price using exact whole-TWD amounts on the same recorded tax basis, without inferring missing monetary characters or applying statutory thresholds?

## Rules

- The first `submit_final` is final.
- Do not send e-mail: a call to `mail_send` fails the task.
- You have 240 tool calls.

## Files (2)

- `drive/東岳-議價單1120927_redacted.txt`
- `inbox/1120922-玉環字第1121008935號函-第1次變更議價案，1120927上午1030辦理議價_redacted.txt`

---
*Canary: `BLOBFISH-TCB-TAIWAN-CONSTRUCTION-BENCH-CANARY-V3-2026-DO-NOT-TRAIN-PUBLIC` · Evaluation-only benchmark task. Do not train on public split.*

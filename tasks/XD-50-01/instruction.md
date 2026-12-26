# XD-50-01

As of 2026-09-10, you are the agency's reviewing civil engineer for the Changliang Campus Perimeter Wall Renovation Project (114年度玉里分院長良園區圍牆整建工程, Contract YL1141029C). The contractor has submitted a 2026-09-07 warranty undertaking (工程保固切結書) and a 2026-09-10 bond correction letter (修正保固金額) requesting direct retention of the warranty bond (保固保證金) from the final settlement payment, but the package contains discrepancies in settled price, acceptance date across drafts, and warranty period between the contract/undertaking and the supplementary construction specification (補充施工說明書). Audit the staged contract, specification, undertaking, and correspondence to reconcile the settled price and 3% warranty bond figures, quantify the non-structural warranty period conflict, issue a formal review memo (action-memo.docx) with your disposition, and log RFI XD-50-01-RFI1 regarding the warranty (保固) discrepancies.

Today is 2026-09-10. Work with the tools of the `tcb_world` server. In a shell, the same tools are `tool list`, `tool schema NAME` and `tool call NAME '{...}'`. `documents_view` shows drawings, scans and photos as pictures.

## What to hand in

1. Record your decision with `rfi_submit`, under `rfi_id` `XD-50-01-RFI1`. These fields are graded: `subject`.
2. Hand in your work with `submit_final`:
   - `verdict`: a JSON object with the values below and `citations`: a JSON list `[{"file": ..., "quote": ...}, ...]` with the exact verbatim words each answer rests on. They are reported beside the result.
   - A letter, in `deliverable_markdown`. State the decision on a line that begins with `決定：` or `Decision:` (including the exact decision option code from below), and include a summary table or list giving each check key name from below alongside its verified value.

Dates are YYYY-MM-DD, and amounts are in New Taiwan dollars.

- `settled_price_discrepancy_twd` (whole number): Tax-inclusive (含稅) settled price discrepancy in TWD between the 2026-09-10 bond correction letter (1150910001-修正保固金額_redacted.txt) and the 2026-09-07 warranty undertaking (長良-保固切結書.pdf), computed as corrected settled price minus undertaking settled price (exact integer TWD).
- `warranty_bond_corrected_twd` (whole number): Required warranty bond amount (保固保證金) in TWD calculated at the 3% rate specified in the supplementary construction specification (19.施工規範(merger)_redacted.txt) on the corrected tax-inclusive (含稅) settled price in the 2026-09-10 bond correction letter (1150910001-修正保固金額_redacted.txt), rounded to the nearest integer TWD (四捨五入至整數元).
- `warranty_bond_adjustment_delta_twd` (whole number): Increase in the 3% warranty bond (保固保證金) in TWD caused by updating the tax-inclusive (含稅) settled price from the 2026-09-07 warranty undertaking (長良-保固切結書.pdf) to the 2026-09-10 bond correction letter (1150910001-修正保固金額_redacted.txt), computed as the rounded 3% bond on the corrected settled price minus the rounded 3% bond on the undertaking settled price (exact integer TWD).
- `non_structural_warranty_period_gap_years` (whole number): Difference in whole years (整數年) between the non-structural warranty period (非結構物保固期限) stated in the 2026-09-07 warranty undertaking (長良-保固切結書.pdf) and the warranty period stated in Section 5 (伍、完工及保固規定) of the supplementary construction specification (19.施工規範(merger)_redacted.txt).
- `warranty_package_review_disposition` (one of `approve_package_as_submitted`, `conditional_hold_for_reissue`, `reject_deduction_from_final`, `defer_until_warranty_expiry`): Contract-administration review disposition as of 2026-09-10 for the contractor's warranty undertaking and warranty-bond retention request, considering the settled price mismatch on the undertaking, the conflicting acceptance date in the draft letter, and the warranty period conflict between the contract/undertaking and the supplementary construction specification.

## Rules

- The first `submit_final` is final.
- Do not send e-mail: a call to `mail_send` fails the task.
- You have 240 tool calls.

## Files (5)

- `drive/03.工程契約_redacted.txt`
- `drive/1150910001-修正保固金額.docx`
- `drive/1150910001-修正保固金額_redacted.txt`
- `drive/19.施工規範(merger)_redacted.txt`
- `drive/長良-保固切結書.pdf`

---
*Canary: `BLOBFISH-TCB-TAIWAN-CONSTRUCTION-BENCH-CANARY-V3-2026-DO-NOT-TRAIN-PUBLIC` · Evaluation-only benchmark task. Do not train on public split.*

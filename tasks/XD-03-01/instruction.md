# XD-03-01

As of 2025-12-04, prepare an action-memo.docx letter for the hospital procurement team reviewing the second tender for 玉里分院長良園區圍牆整建工程. Reconcile the 公開招標公告, 投標須知 and 決標公告 to audit the original 押標金 arrangements, quantify the balance under a full-face conversion to 履約保證金 and decide what the available records support for closing the security review. State your disposition on a 決定： line and submit RFI XD-03-01-RFI1 with 押標金 in the subject requesting confirmation of the conversion basis, applicable reduction eligibility and supporting payment evidence.

Today is 2025-12-04. Work with the tools of the `tcb_world` server. In a shell, the same tools are `tool list`, `tool schema NAME` and `tool call NAME '{...}'`. `documents_view` shows drawings, scans and photos as pictures.

## What to hand in

1. Record your decision with `rfi_submit`, under `rfi_id` `XD-03-01-RFI1`. These fields are graded: `subject`.
2. Hand in your work with `submit_final`:
   - `verdict`: a JSON object with the values below and `citations`: a JSON list `[{"file": ..., "quote": ...}, ...]` with the exact verbatim words each answer rests on. They are reported beside the result.
   - A letter, in `deliverable_markdown`. State the decision on a line that begins with `決定：` or `Decision:` (including the exact decision option code from below), and include a summary table or list giving each check key name from below alongside its verified value.

Dates are YYYY-MM-DD, and amounts are in New Taiwan dollars.

- `changliang_wall_bank_security_term_days` (whole number): For the 長良園區圍牆 tender, reconcile the original 投標文件有效期 with the additional validity required for a bank's written joint guarantee furnished as 押標金. How many calendar days after 開標 must the original guarantee remain effective, excluding the opening day and any subsequent extensions? Report exact whole days.
- `changliang_wall_cash_lodgement_channel_review` (one of `portal_and_cashier`, `cashier_and_remittance`, `portal_and_remittance`, `opening_room_and_cashier`): For the hospital wall tender, reconcile the case-specific online payment availability in 公開招標公告 with the cash 押標金 procedures and evidence-placement requirements in 投標須知. Which pair of payment channels can be supported for timely cash lodgement with proof enclosed in the tender envelope?
- `changliang_wall_full_face_transfer_balance_twd` (whole number): Using the hospital's published 總決標金額 at its stated gross face value (含稅口徑，不另加減營業稅), the selected 履約保證金 provision and the full fixed 押標金 reconciled across the tender papers, calculate the additional amount required for full-face conversion before any preferential reduction. Report exact whole NT dollars without intermediate rounding or treating the calculated balance as proof of payment.
- `changliang_wall_dec04_security_closeout` (one of `close_standard_conversion`, `close_preferential_conversion`, `hold_for_reconciliation`, `reject_and_forfeit_security`): As of the 長良園區圍牆 決標公告 date, what disposition is supported for the 押標金 conversion review after reconciling the awardee's disclosed enterprise status, the specifically selected reduction criteria, the conversion acceptance provision and the available evidence of actual settlement? Distinguish an amount calculated from the tender papers from an established payment or breach.

## Rules

- The first `submit_final` is final.
- Do not send e-mail: a call to `mail_send` fails the task.
- You have 240 tool calls.

## Files (3)

- `drive/02.投標須知_redacted.txt`
- `drive/2025-12-04_決標公告_redacted.txt`
- `drive/公開招標_redacted.txt`

---
*Canary: `BLOBFISH-TCB-TAIWAN-CONSTRUCTION-BENCH-CANARY-V3-2026-DO-NOT-TRAIN-PUBLIC` · Evaluation-only benchmark task. Do not train on public split.*

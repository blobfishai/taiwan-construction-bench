# XD-01-01

As of 2025-11-17, the hospital branch has asked you to review the advertised bidding schedule for the 長良園區圍牆整建工程 against the earlier 玉里分院及長良園區公開招標公告. Reconcile the procurement identity, scope and budget, then audit the November 等標期 against the ordinary 招標期限標準 requirements using the documented tender channels. Prepare action-memo.docx in Traditional Chinese with a 決定： line addressing whether the available records substantiate the advertised schedule, and submit an RFI identified as XD-01-01-RFI1 with 等標期 in the subject requesting the records needed to resolve your findings.

Today is 2025-11-17. Work with the tools of the `tcb_world` server. In a shell, the same tools are `tool list`, `tool schema NAME` and `tool call NAME '{...}'`. `documents_view` shows drawings, scans and photos as pictures.

## What to hand in

1. Record your decision with `rfi_submit`, under `rfi_id` `XD-01-01-RFI1`. These fields are graded: `subject`.
2. Hand in your work with `submit_final`:
   - `verdict`: a JSON object with the values below and `citations`: a JSON list `[{"file": ..., "quote": ...}, ...]` with the exact verbatim words each answer rests on. They are reported beside the result.
   - A letter, in `deliverable_markdown`. State the decision on a line that begins with `決定：` or `Decision:` (including the exact decision option code from below), and include a summary table or list giving each check key name from below alongside its verified value.

Dates are YYYY-MM-DD, and amounts are in New Taiwan dollars.

- `changliang_wall_scope_budget_contraction_twd` (whole number): Quantify the decrease in published 預算金額 from the May wall procurement to the November procurement as part of the tender continuity review. Report the positive difference in whole NT dollars using the published budget amounts without converting between 含稅 and 未稅 or rounding.
- `changliang_wall_retender_identity_matrix` (one of `same_number_scope_changed_class_changed`, `new_number_scope_changed_class_same`, `new_number_scope_changed_class_changed`, `new_number_scope_same_class_changed`): Reconcile the May and November 標案案號, the sites expressly named in each 標案名稱, and the response to 本採購案是否屬於建築工程. Select the combination that accurately describes the changes relevant to identifying the preceding tender. Class refers to the building-engineering designation, not the general 工程類 classification.
- `changliang_november_advertised_submission_days` (whole number): Calculate the November 長良園區公告's scheduled bid preparation interval in whole calendar days from 公告日 to 截止投標. Use the calendar-date difference, excluding the publication date and including the scheduled submission date, without rounding or substituting the print or opening date.
- `changliang_november_documented_wait_minimum_days` (whole number): Determine the ordinary minimum 等標期 in whole calendar days for the November 長良園區工程 under 招標期限標準第2條及第9條. Apply all available reductions supported by that notice's procurement tier, 公開閱覽, 電子領標 and 電子投標 entries, without applying a repeat-tender exception. Report an exact integer.
- `changliang_wall_predecessor_linkage_disposition` (one of `accept_may_as_predecessor`, `accept_november_round_marker`, `defer_pending_linkage_records`, `reject_repeat_status_finally`): What disposition should the reviewer record for the November 等標期 when reconciling the two notices' procurement identity, published scope, budget, 招標狀態 and 新增公告傳輸次數? Distinguish acceptance based on the May notice, acceptance based on the November round marker, deferral for supporting predecessor records, and a conclusive rejection of repeat-tender status. Decide solely on the evidence available as of the review date.

## Rules

- The first `submit_final` is final.
- Do not send e-mail: a call to `mail_send` fails the task.
- You have 240 tool calls.

## Files (3)

- `drive/2025-11-17_公開招標_redacted.txt`
- `drive/公開招標公告_redacted.txt`
- `drive/法規/法規-招標期限.txt`

---
*Canary: `BLOBFISH-TCB-TAIWAN-CONSTRUCTION-BENCH-CANARY-V3-2026-DO-NOT-TRAIN-PUBLIC` · Evaluation-only benchmark task. Do not train on public split.*

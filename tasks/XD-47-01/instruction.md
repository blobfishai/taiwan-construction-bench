# XD-47-01

As of 2026-07-30 (中華民國115年7月30日), review the completion verification and post-completion documentation file for the 114年度玉里分院長良園區圍牆整建工程 (Contract No. YL1141029C) undertaken by 東岳營造有限公司 under supervision of 隆成工程顧問有限公司. Reconcile the Completion Report Form (工程竣工報告表), the 115年7月8日 Completion Confirmation Record (竣工確認紀錄), and the agency's 115年7月30日 reply regarding the missing as-built drawings and settlement documents (工程竣工圖表等相關資料) to audit the actual construction duration, field-verified PC repair measurements, contractual document submission deadline, accrued late-submission penalty days through 2026-07-30, and administrative disposition. Prepare the formal review action memo (action-memo.docx) and submit RFI `XD-47-01-RFI1` addressing the overdue completion documentation (`竣工`) status.

Today is 2026-07-30. Work with the tools of the `tcb_world` server. In a shell, the same tools are `tool list`, `tool schema NAME` and `tool call NAME '{...}'`. `documents_view` shows drawings, scans and photos as pictures.

## What to hand in

1. Record your decision with `rfi_submit`, under `rfi_id` `XD-47-01-RFI1`. These fields are graded: `subject`.
2. Hand in your work with `submit_final`:
   - `verdict`: a JSON object with the values below and `citations`: a JSON list `[{"file": ..., "quote": ...}, ...]` with the exact verbatim words each answer rests on. They are reported beside the result.
   - A letter, in `deliverable_markdown`. State the decision on a line that begins with `決定：` or `Decision:` (including the exact decision option code from below), and include a summary table or list giving each check key name from below alongside its verified value.

Dates are YYYY-MM-DD, and amounts are in New Taiwan dollars.

- `changliang_actual_construction_duration_days` (whole number): Compute the contractor's actual total construction duration in calendar days for the Changliang Campus Perimeter Wall Renovation Project (114年度玉里分院長良園區圍牆整建工程), counted inclusively from the recorded commencement date (開工日期) through the actual completion date (實際竣工日期) on the Completion Report Form (工程竣工報告表). Report as an exact integer.
- `changliang_asbuilt_submission_deadline` (date, YYYY-MM-DD): Determine the contractual deadline date (ISO format YYYY-MM-DD) by which 東岳營造有限公司 was required to submit the as-built drawings and completion settlement documents (工程竣工圖表等相關資料) to the supervision unit under Contract Article 15(2) (工程契約第15條第2款), counted as 15 calendar days starting the day after the verified completion date.
- `changliang_pc_repair_total_excess_width_cm` (whole number): From the 115年7月8日 Completion Confirmation Record (竣工確認紀錄), sum the excess width in centimeters (actual measured width minus drawing-specified width) across all inspected 10cm-thick 140kg/cm2 PC damaged-surface repair locations (破損面修補 10cm 厚 140kg/cm2PC). Report as an exact integer in cm.
- `changliang_asbuilt_late_penalty_accrued_days` (whole number): As of 2026-07-30 (115年7月30日), compute the number of calendar days of late-submission liquidated damages (遲延違約計罰) accrued for the unsubmitted as-built drawings and settlement documents, counted inclusively from the penalty accrual start date stated in Letter 北總玉醫秘字第1150003338號 through 2026-07-30. Report as an exact integer.
- `changliang_asbuilt_package_review_disposition` (one of `accept_and_schedule_inspection`, `reject_and_assess_late_penalty`, `revoke_completion_confirmation`, `grant_retroactive_due_extension`): Select the contractually proper administrative disposition as of 2026-07-30 regarding 東岳營造有限公司's 115年7月24日 letter purporting to submit the completion settlement documents without enclosing them, given the prior 115年7月8日 completion confirmation and Contract Articles 15(2) and 17.

## Rules

- The first `submit_final` is final.
- Do not send e-mail: a call to `mail_send` fails the task.
- You have 240 tool calls.

## Files (3)

- `drive/1150714 北總玉醫秘字第1150003162號 於7月4日申報竣工案，業於115年7月8日辦理竣工查驗確認之驗收先_redacted.txt`
- `drive/1150730 北總玉醫秘字第1150003338號 提送竣工結算相關資料一案，復如說明_redacted.txt`
- `inbox/1150715北總玉醫秘字第1150100479號 工程竣工報告表_redacted.txt`

---
*Canary: `BLOBFISH-TCB-TAIWAN-CONSTRUCTION-BENCH-CANARY-V3-2026-DO-NOT-TRAIN-PUBLIC` · Evaluation-only benchmark task. Do not train on public split.*

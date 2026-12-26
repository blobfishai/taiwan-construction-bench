# XD-41-01

As of 2023-08-25, you are auditing the air pollution control fee (營建工程空氣污染防制費) filing and calculation submittal `XD-41-01-SUB1` for Yushan National Park Headquarters' `112年八通關越道東段設施整修工程` (Contract No. `112-d10`, Control No. `U112UDZ018-1`) following the contractor's 2023-08-24 overdue payment slip application (`空污費逾期繳款申請書`). Review the contract documents, supplemental terms, commencement affidavit (`開工切結書`), explanatory statement (`說明書`), the contractor's air-fee calculation workbook (`16.空污費試算表.xlsx`), and the official Air Pollution Control Fee Regulations to verify the statutory work tier, recalculate the base fee, reconcile the discrepancy against the contractor's calculator, measure the elapsed delay from certified actual site entry to the overdue application, and record your formal disposition on `XD-41-01-SUB1` in a structured audit workbook.

Today is 2023-08-25. Work with the tools of the `tcb_world` server. In a shell, the same tools are `tool list`, `tool schema NAME` and `tool call NAME '{...}'`. `documents_view` shows drawings, scans and photos as pictures.

## What to hand in

1. Record your decision with `submittal_disposition_set`, under `submittal_id` `XD-41-01-SUB1`. These fields are graded: `disposition`, `statutory_basis`. Valid `disposition` values: `APPROVE`, `REJECT`, `HOLD_FOR_RETEST`.
2. Hand in your work with `submit_final`:
   - `verdict`: a JSON object with the values below and `citations`: a JSON list `[{"file": ..., "quote": ...}, ...]` with the exact verbatim words each answer rests on. They are reported beside the result.
   - A workbook, in `workpaper_sheets` (or a file in `workpaper_xlsx_b64`). Give each calculated value its own row whose label includes its exact check key from below (e.g. `key_name`), and calculate it with an Excel formula from its inputs.

Dates are YYYY-MM-DD, and amounts are in New Taiwan dollars.

- `batong_trail_air_fee_grade` (whole number): Determine the statutory air pollution control fee work category and tier (營建工程類別及等級) for 112年八通關越道東段設施整修工程 under 營建工程空氣污染防制設施管理辦法 §§3, 4 and Table 1 based on the project scope and tax-exclusive contract price (未稅契約價金) Return integer 1 (Class 1 / 第一級), 2 (Class 2 / 第二級), or 3 (Class 3 / 第三級).
- `batong_statutory_base_air_fee_ntd` (whole number): Compute the statutory base air pollution control fee (營建工程空氣污染防制費本費, excluding any late surcharge or interest) in NTD for 112年八通關越道東段設施整修工程 using the tax-exclusive contract price (契約價金未稅) and the applicable statutory rate, rounded to the nearest integer NTD.
- `batong_calc_base_fee_shortfall_ntd` (whole number): Reconcile the statutory base air pollution control fee against the contractor's 111-rate calculator base fee (估算申報繳納營建空污費, excluding late surcharge) in drive/16.空污費試算表.xlsx. What is the base-fee shortfall (statutory base fee minus calculator base fee, in NTD, rounded to the nearest integer)?
- `batong_mobilization_to_overdue_app_days` (whole number): Using the park service's commencement affidavit (drive/04.開工切結書_redacted.txt) and the contractor's overdue payment slip application (inbox/空污費逾期繳款申請書.docx), how many calendar days elapsed from the certified actual site-entry date (實際進場施作日期) to the date of the overdue payment slip application, computed by exact date subtraction (application_date - actual_entry_date)?
- `batong_air_fee_submittal_disposition` (one of `approve_submitted_fee`, `reject_wrong_category`, `hold_for_area_retest`): Under the contract (drive/01工程採購契約1120411-f1.docx Article 3(4) and drive/002工程契約條款補充規定1120105-f1.docx) and the Air Pollution Control Fee Regulations, what audit disposition should be issued for the contractor's air pollution fee calculation submittal XD-41-01-SUB1 (drive/16.空污費試算表.xlsx)?

## Rules

- The first `submit_final` is final.
- Do not send e-mail: a call to `mail_send` fails the task.
- You have 240 tool calls.

## Files (8)

- `drive/002工程契約條款補充規定1120105-f1.docx`
- `drive/01工程採購契約1120411-f1.docx`
- `drive/04.開工切結書_redacted.txt`
- `drive/16.空污費試算表.xlsx`
- `drive/寄件備份-001_公司營運_2023_redacted.txt`
- `drive/法規/法規-營建工程空氣污染防制費.txt`
- `drive/說  明  書.docx`
- `inbox/空污費逾期繳款申請書.docx`

---
*Canary: `BLOBFISH-TCB-TAIWAN-CONSTRUCTION-BENCH-CANARY-V3-2026-DO-NOT-TRAIN-PUBLIC` · Evaluation-only benchmark task. Do not train on public split.*

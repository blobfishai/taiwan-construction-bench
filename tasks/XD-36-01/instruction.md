# XD-36-01

As of 2026-05-14, review the Veterans Affairs Council construction audit record (工程施工查核小組查核紀錄, 查核日期 115年4月29日, 查核分數 76 乙等) and the contractor's internal rectification tracking draft (改善-長良.docx) for the Taipei Veterans General Hospital Yuli Branch Changliang Campus Perimeter Wall Reconstruction Project (114年度玉里分院長良園區圍牆整建工程, submittal ID XD-36-01-SUB1). Reconcile the recorded cumulative expenditure shortfall, remaining contract duration after the audit date, supervision-unit quality deduction points (扣點), and the contractor's internal rectification workstream count across the staged project records. Prepare an engineering review action memo (action-memo.docx) and record your submittal disposition for XD-36-01-SUB1 with the governing audit basis.

Today is 2026-05-14. Work with the tools of the `tcb_world` server. In a shell, the same tools are `tool list`, `tool schema NAME` and `tool call NAME '{...}'`. `documents_view` shows drawings, scans and photos as pictures.

## What to hand in

1. Record your decision with `submittal_disposition_set`, under `submittal_id` `XD-36-01-SUB1`. These fields are graded: `disposition`, `statutory_basis`. Valid `disposition` values: `APPROVE`, `REJECT`, `HOLD_FOR_RETEST`.
2. Hand in your work with `submit_final`:
   - `verdict`: a JSON object with the values below and `citations`: a JSON list `[{"file": ..., "quote": ...}, ...]` with the exact verbatim words each answer rests on. They are reported beside the result.
   - A letter, in `deliverable_markdown`. State the decision on a line that begins with `決定：` or `Decision:` (including the exact decision option code from below), and include a summary table or list giving each check key name from below alongside its verified value.

Dates are YYYY-MM-DD, and amounts are in New Taiwan dollars.

- `changliang_march_expenditure_shortfall_twd` (whole number): Compute the cumulative expenditure shortfall in whole TWD as of the end of March 2026 (截至115年03月止), defined as planned cumulative expenditure minus actual cumulative expenditure using the contract-basis figures printed in thousands of TWD in the 2026-05-14 audit record (convert 千元 to whole TWD without applying any separate tax adjustment).
- `changliang_remaining_days_audit_to_completion` (whole number): Compute the remaining contract calendar days from the audit date (115年04月29日 / 2026-04-29) through the scheduled completion date (115年05月17日 / 2026-05-17), calculated as scheduled completion date minus audit date in calendar days (exclusive of the audit date, inclusive of the scheduled completion date).
- `changliang_supervisor_recorded_deduction_points` (whole number): Sum the total quality deduction points (扣點) explicitly recorded against the supervision unit (監造單位, defect codes 4.02.*, items 1 through 7) in the staged 2026-05-14 audit record.
- `changliang_contractor_workstream_defects_total` (whole number): Sum the total number of numbered audit defect items allocated across the contractor's three internal rectification groups (office/QA paperwork items, field before/during/after photo items, and executive acceleration-schedule item, excluding the separate 其他建議 recommendation) in drive/改善-長良.docx.
- `changliang_audit_rectification_submittal_disposition` (one of `approve_rectification_package`, `reject_incomplete_draft`, `hold_for_material_retest`): Determine the engineering review disposition as of 2026-05-14 for the contractor's audit rectification submittal draft (XD-36-01-SUB1) based on the staged audit record and internal tracking sheet.

## Rules

- The first `submit_final` is final.
- Do not send e-mail: a call to `mail_send` fails the task.
- You have 240 tool calls.

## Files (3)

- `drive/2026-05-14_1150514 北總玉醫秘字第1159904577號 115年5月25日前檢附缺失改善成果報告1是3分函報本院_redacted.txt`
- `drive/改善-長良.docx`
- `inbox/1150313 北總玉醫秘字第1159902388號-1150429查核全院區路面及排水設施改善工程(B區)及114年度_redacted.txt`

---
*Canary: `BLOBFISH-TCB-TAIWAN-CONSTRUCTION-BENCH-CANARY-V3-2026-DO-NOT-TRAIN-PUBLIC` · Evaluation-only benchmark task. Do not train on public split.*

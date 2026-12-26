# XD-45-01

As of 2023-12-27, you are conducting a three-stage construction photo evidence and completion quantity audit (施工前/施工中/施工後照片與竣工數量查驗) for Contract 112-d10 (112年八通關越道東段設施整修工程). Reconcile the 2023-12-25 completion quantity check sheet (竣工數量查驗單) against the 2023-12-27 acceptance inspection record (驗收紀錄) in `workpaper.xlsx` to quantify all unticked photo-deficient contract line items, compute the total typhoon landslide trail-clearing length lacking after-construction photos, cross-identify the Dafen Cabin acceptance defect item numbers lacking photo documentation, verify the formal rectification photo submission deadline, and determine the appropriate photo-QC settlement disposition. Submit formal RFI `XD-45-01-RFI1` to the supervision and contractor team documenting the missing construction photo evidence (照片) and required verification deliverables.

Today is 2023-12-27. Work with the tools of the `tcb_world` server. In a shell, the same tools are `tool list`, `tool schema NAME` and `tool call NAME '{...}'`. `documents_view` shows drawings, scans and photos as pictures.

## What to hand in

1. Record your decision with `rfi_submit`, under `rfi_id` `XD-45-01-RFI1`. These fields are graded: `subject`.
2. Hand in your work with `submit_final`:
   - `verdict`: a JSON object with the values below and `citations`: a JSON list `[{"file": ..., "quote": ...}, ...]` with the exact verbatim words each answer rests on. They are reported beside the result.
   - A workbook, in `workpaper_sheets` (or a file in `workpaper_xlsx_b64`). Give each calculated value its own row whose label includes its exact check key from below (e.g. `key_name`), and calculate it with an Excel formula from its inputs.

Dates are YYYY-MM-DD, and amounts are in New Taiwan dollars.

- `total_photo_deficient_line_items` (whole number): Total number of unticked active contract line items (符合 blank, excluding deducted item 2.4 減項) on the 2023-12-25 completion quantity check sheet (竣工數量查驗單) flagged in 備註2 for missing or unclear construction photos (尚缺施工...照片 or 施工後照片不清楚). Express as an exact integer count of line items.
- `trail_clearing_length_missing_after_photos_m` (whole number): Combined trail-clearing length in meters (m) across typhoon landslide clearing items 8.5 and 8.6 on the 2023-12-25 completion quantity check sheet (竣工數量查驗單) corresponding specifically to the mileage stations flagged in 備註2 as missing after-construction photos (尚缺施工後照片). Express as an exact integer in meters.
- `dafen_defect_items_missing_photos` (list of names): Exact set of contract line item numbers (項次) in Section 六 (大分山屋(42.3K)前周邊整修工程) that are both unticked for missing construction photos on the 2023-12-25 completion quantity check sheet (竣工數量查驗單) and cited as acceptance defects (缺失1至缺失3) requiring supervisor-verified rectification photos in the 2023-12-27 acceptance record (驗收紀錄).
- `rectification_photo_report_deadline` (date, YYYY-MM-DD): Formal submission deadline (YYYY-MM-DD, converted from ROC calendar date) stated in the 2023-12-27 acceptance record (驗收紀錄) by which the contractor must submit the formal defect rectification report containing supervisor-verified improvement photos (驗收缺失改善報告（含監造單位確核之改善照片等資料）).
- `photo_qc_settlement_disposition` (one of `approve_full_settlement_without_photos`, `withhold_acceptance_pending_photo_audit`, `waive_missing_photos_via_site_log_only`, `terminate_contract_for_missing_photos`): Appropriate photo-evidence QC and acceptance disposition as of 2023-12-27 given the unticked items lacking three-stage construction photos (施工前中後照片), unclear suspension-bridge after-photos, and three unresolved Dafen Cabin acceptance defects requiring supervisor-verified rectification photos.

## Rules

- The first `submit_final` is final.
- Do not send e-mail: a call to `mail_send` fails the task.
- You have 240 tool calls.

## Files (2)

- `drive/112八通關-竣工數量查驗單1121225.xlsx`
- `drive/驗收缺失紀錄_redacted.txt`

---
*Canary: `BLOBFISH-TCB-TAIWAN-CONSTRUCTION-BENCH-CANARY-V3-2026-DO-NOT-TRAIN-PUBLIC` · Evaluation-only benchmark task. Do not train on public split.*

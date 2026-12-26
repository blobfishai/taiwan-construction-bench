# XD-33-01

As of 2023-07-20, you are auditing the material submittal record for the 4.9K 佳心駐在所新設露營板 framing (item 壹.三.3.3-C型鋼) under Yushan National Park Headquarters' (玉山國家公園管理處) 112年八通關越道東段設施整修工程 contract, built by 東岳營造有限公司 under the supervision of [REDACTED_PERSON]建築師事務所. Reconcile the contractor's initial C-channel submittal (岳字第1120614002號, submittal ID XD-33-01-SUB1, whose 材料設備送審規範比較表 leaves 審查結果 blank) and its July 18 resubmittal (岳字第1120718001號, 不鏽鋼方管) against Contract Drawing A5 (圖說A5). Prepare your audit workpaper (workpaper.xlsx) with formula-driven calculations of the dimensional shortfall, wall-thickness change, and submittal turnaround period, identify any remaining specification deviation in the second submittal relative to Drawing A5, and record the formal disposition for submittal XD-33-01-SUB1 using submittal_disposition_set with the contract drawing basis.

Today is 2023-07-20. Work with the tools of the `tcb_world` server. In a shell, the same tools are `tool list`, `tool schema NAME` and `tool call NAME '{...}'`. `documents_view` shows drawings, scans and photos as pictures.

## What to hand in

1. Record your decision with `submittal_disposition_set`, under `submittal_id` `XD-33-01-SUB1`. These fields are graded: `disposition`, `statutory_basis`. Valid `disposition` values: `APPROVE`, `REJECT`, `HOLD_FOR_RETEST`.
2. Hand in your work with `submit_final`:
   - `verdict`: a JSON object with the values below and `citations`: a JSON list `[{"file": ..., "quote": ...}, ...]` with the exact verbatim words each answer rests on. They are reported beside the result.
   - A workbook, in `workpaper_sheets` (or a file in `workpaper_xlsx_b64`). Give each calculated value its own row whose label includes its exact check key from below (e.g. `key_name`), and calculate it with an Excel formula from its inputs.

Dates are YYYY-MM-DD, and amounts are in New Taiwan dollars.

- `batong112_deck_frame_first_submittal_width_shortfall_mm` (whole number): Compute the cross-section width shortfall (in mm, exact integer) of the first submittal's C-channel (壹.三.3.3-C型鋼- 材料設備送審規範比較表) compared with the frame cross-section width required on Contract Drawing A5 for the 4.9K 佳心駐在所新設露營板 skeleton.
- `batong112_deck_frame_resubmittal_thickness_delta_mm` (number, within 0.01): Compute the wall-thickness reduction (in mm, rounded to 1 decimal place) from the C-channel offered in the first submittal (岳字第1120614002號) to the stainless steel square tube offered in the second submittal (岳字第1120718001號).
- `batong112_deck_frame_submittal_cycle_elapsed_days` (whole number): Compute the elapsed calendar days (exact integer, simple calendar-day difference: second submittal issue date minus first submittal issue date, excluding the start date) between the contractor's first deck-frame submittal (岳字第1120614002號) and its second submittal (岳字第1120718001號).
- `batong112_second_submittal_remaining_a5_deviation` (one of `profile_changed_channel_to_tube`, `thickness_below_drawing_minimum`, `material_still_galvanised_steel`, `outer_width_still_under_spec_cm`): After reconciling the July 18 second submittal (岳字第1120718001號, 不鏽鋼方管 10cm×10cm×2.0mm) against Contract Drawing A5 (不鏽鋼C型鋼骨架, 10*10cm, t = 2mm以上), identify the sole remaining specification deviation between the resubmitted product and Drawing A5.
- `batong112_first_submittal_formal_audit_disposition` (one of `APPROVE`, `REJECT`, `HOLD_FOR_RETEST`): Determine the formal audit disposition to record for the contractor's first deck-frame submittal (submittal ID XD-33-01-SUB1, Ref. 岳字第1120614002號 and 壹.三.3.3-C型鋼- 材料設備送審規範比較表) when audited directly against Contract Drawing A5.

## Rules

- The first `submit_final` is final.
- Do not send e-mail: a call to `mail_send` fails the task.
- You have 240 tool calls.

## Files (5)

- `drive/1120614-1120614002檢送c型鋼材料送審一式二份.docx`
- `drive/1120718-1120718001檢送不鏽鋼方管料送審一式三份.docx`
- `drive/112八通關-監造月報及記錄表(1120604-1120630)(已用印_redacted.txt`
- `drive/A5_redacted.txt`
- `drive/壹.三.3.3-C型鋼- 材料設備送審規範比較表.docx`

---
*Canary: `BLOBFISH-TCB-TAIWAN-CONSTRUCTION-BENCH-CANARY-V3-2026-DO-NOT-TRAIN-PUBLIC` · Evaluation-only benchmark task. Do not train on public split.*

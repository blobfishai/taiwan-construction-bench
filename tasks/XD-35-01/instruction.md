# XD-35-01

As of 2023-12-04, you are the supervising licensed civil engineer reviewing the contractor's corrective-action submittal (岳字第1121204002號, submittal ID XD-35-01-SUB1) for the 112年八通關越道東段設施整修工程 camping-deck (露營板) deficiency cited in the 2023-11-15 inspection notice (玉環字第1121011096號函). Reconcile the contractor's earlier self-inspection record (表3-2 露營板工程自主檢查表) against the 2023-12-04 deficiency-rectification package (施工查驗缺失改善), verify the elapsed rectification duration and nominal member-layout geometry from the inspection criteria, and issue a formal review letter (action-memo.docx) with your disposition on XD-35-01-SUB1.

Today is 2023-12-04. Work with the tools of the `tcb_world` server. In a shell, the same tools are `tool list`, `tool schema NAME` and `tool call NAME '{...}'`. `documents_view` shows drawings, scans and photos as pictures.

## What to hand in

1. Record your decision with `submittal_disposition_set`, under `submittal_id` `XD-35-01-SUB1`. These fields are graded: `disposition`, `statutory_basis`. Valid `disposition` values: `APPROVE`, `REJECT`, `HOLD_FOR_RETEST`.
2. Hand in your work with `submit_final`:
   - `verdict`: a JSON object with the values below and `citations`: a JSON list `[{"file": ..., "quote": ...}, ...]` with the exact verbatim words each answer rests on. They are reported beside the result.
   - A letter, in `deliverable_markdown`. State the decision on a line that begins with `決定：` or `Decision:` (including the exact decision option code from below), and include a summary table or list giving each check key name from below alongside its verified value.

Dates are YYYY-MM-DD, and amounts are in New Taiwan dollars.

- `batong_rectification_elapsed_days` (whole number): Elapsed calendar days from the inspection deficiency notice letter (玉環字第1121011096號函) to the contractor's corrective-action submission letter (岳字第1121204002號), computed as submission date minus notice date (exact integer, in days).
- `batong_wpc_board_center_pitch_mm` (whole number): Nominal center-to-center pitch (中心距, one board width plus one joint spacing) of adjacent WPC decking boards (塑木) per the 材料 and 安裝間距 criteria in 表3-2 露營板工程自主檢查表, in millimeters (mm, exact integer).
- `batong_steel_tube_clear_gap_cm` (whole number): Nominal clear face-to-face gap (淨間距) between adjacent stainless steel square tubes (不鏽鋼方管) derived from the tube cross-sectional width under 材料 and center-to-center spacing under 安裝間距 in 表3-2 露營板工程自主檢查表, in centimeters (cm, exact integer).
- `batong_deck_rectification_disposition` (one of `APPROVE`, `REJECT`, `HOLD_FOR_RETEST`): Disposition for the contractor's 2023-12-04 camping-deck deficiency rectification submittal (岳字第1121204002號, submittal ID XD-35-01-SUB1) under three-tier QC re-verification standards: APPROVE (accept and close deficiency), REJECT (reject repair and order rework), or HOLD_FOR_RETEST (hold pending re-inspection and verification records).

## Rules

- The first `submit_final` is final.
- Do not send e-mail: a call to `mail_send` fails the task.
- You have 240 tool calls.

## Files (2)

- `drive/3.1121204缺失改善_redacted.txt`
- `drive/露營板自主檢查表1121015.pdf`

---
*Canary: `BLOBFISH-TCB-TAIWAN-CONSTRUCTION-BENCH-CANARY-V3-2026-DO-NOT-TRAIN-PUBLIC` · Evaluation-only benchmark task. Do not train on public split.*

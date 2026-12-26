# XD-05-01

As of 2024-01-26, prepare an action-memo.docx for the owner's review of the 112年八通關越道東段設施整修工程 contractor's October 履約保證金退還申請. Reconcile the attached 領據 with the statutory percentage-based bond guideline and examine the 施工日誌 against the two 估驗計價核定函 available on the application date. State your finding on the evidentiary basis for the requested release in a 決定： line, distinguishing the contractor's cited 第14條 from the evidence actually available. Submit an RFI requesting the contractual release provision and supporting valuation reconciliation, using ID XD-05-01-RFI1 and including 履約保證金 in the subject.

Today is 2024-01-26. Work with the tools of the `tcb_world` server. In a shell, the same tools are `tool list`, `tool schema NAME` and `tool call NAME '{...}'`. `documents_view` shows drawings, scans and photos as pictures.

## What to hand in

1. Record your decision with `rfi_submit`, under `rfi_id` `XD-05-01-RFI1`. These fields are graded: `subject`.
2. Hand in your work with `submit_final`:
   - `verdict`: a JSON object with the values below and `citations`: a JSON list `[{"file": ..., "quote": ...}, ...]` with the exact verbatim words each answer rests on. They are reported beside the result.
   - A letter, in `deliverable_markdown`. State the decision on a line that begins with `決定：` or `Decision:` (including the exact decision option code from below), and include a summary table or list giving each check key name from below alongside its verified value.

Dates are YYYY-MM-DD, and amounts are in New Taiwan dollars.

- `batong112_original_price_bond_guideline_twd` (whole number): Compute the percentage-based 履約保證金 guideline ceiling under 押標金保證金暨其他擔保作業辦法第15條 using the original 第3條契約價金（含稅）for 八通關越道東段. Report whole New Taiwan dollars, rounded to the nearest dollar, without using the subsequent settlement amount.
- `batong112_oct27_receipt_original_price_pct` (number, within 0.01): For the October 27 八通關 release application, express the amount written in Chinese financial numerals on the attached 履約保證金領據 as a percentage of the original 含稅契約價金. Report percentage units rounded to two decimal places, using the receipt face amount without grossing it up to the full security.
- `batong112_oct15_log_release_margin_pp` (number, within 0.01): Using the October 15 八通關施工日誌, quantify the signed margin of the recorded 實際進度 over the bond-release percentage requested in the October 27 letter. Use the precise daily-log entry rather than the approximate progress statement in the application. Report percentage points rounded to two decimal places, positive when actual progress exceeds the requested share.
- `batong112_oct27_approved_vs_log_gap_pp` (number, within 0.01): For the 八通關 October 27 bond review, reconcile the October 15 施工日誌實際進度 with the cumulative approved valuation progress documented by the first and second agency approvals issued by the application date. Use the printed individual-period 核定百分比, without reconstructing percentages from payment amounts. Report the daily-log figure less the cumulative approved figure in percentage points, rounded to two decimal places.
- `batong112_oct27_release_evidence_decision` (one of `valuation_supports_log_distinct`, `valuation_short_log_sufficient`, `both_progress_measures_short`, `neither_measure_verifiable`): Which evidentiary finding should the owner record for the October 27 八通關履約保證金 application? Compare the requested share against both the cumulative approved valuation percentages and the dated daily-log actual progress. Classify whether the valuation record supports the requested share while remaining distinct from the site record, only the site record reaches the share, both fall short, or neither can be verified. Limit the finding to documentary support for the requested percentage, without determining final contractual entitlement or actual disbursement.

## Rules

- The first `submit_final` is final.
- Do not send e-mail: a call to `mail_send` fails the task.
- You have 240 tool calls.

## Files (7)

- `drive/01工程採購契約1120411-f1.docx`
- `drive/1120814-營玉環字第1121007290-所送第一次估驗計價核定完成_redacted.txt`
- `drive/1121026-玉環字第1121010310-第2次估驗計價，本處核定完成_redacted.txt`
- `drive/法規/法規-履約保證金.txt`
- `drive/結算驗收證明書-112八通關(final).docx`
- `drive/退還50_1121101_redacted.txt`
- `inbox/1121027-1121027001-退還履約保證金50_(含附件)_redacted.txt`

---
*Canary: `BLOBFISH-TCB-TAIWAN-CONSTRUCTION-BENCH-CANARY-V3-2026-DO-NOT-TRAIN-PUBLIC` · Evaluation-only benchmark task. Do not train on public split.*

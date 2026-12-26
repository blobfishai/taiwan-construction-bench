# XD-25-01

As of 2023-10-11, prepare an engineering review letter (action-memo.docx) for the first design change to 112年八通關越道東段設施整修工程 following the 杜蘇芮 and 卡努 typhoons. Reconcile the 變更概要表, successive 工期計算表, 施工日誌 and 議價通知 to establish the defensible extension, weather-related exclusions and chronology of the 山風一號吊橋護坡修復. Determine how the agency should handle the storm-repair work items before closing the change account, state your recommendation on a 決定： line, and submit an RFI requesting clarification of the documentary discrepancies.

Today is 2023-10-11. Work with the tools of the `tcb_world` server. In a shell, the same tools are `tool list`, `tool schema NAME` and `tool call NAME '{...}'`. `documents_view` shows drawings, scans and photos as pictures.

## What to hand in

1. Record your decision with `rfi_submit`, under `rfi_id` `XD-25-01-RFI1`. These fields are graded: `subject`.
2. Hand in your work with `submit_final`:
   - `verdict`: a JSON object with the values below and `citations`: a JSON list `[{"file": ..., "quote": ...}, ...]` with the exact verbatim words each answer rests on. They are reported beside the result.
   - A letter, in `deliverable_markdown`. State the decision on a line that begins with `決定：` or `Decision:` (including the exact decision option code from below), and include a summary table or list giving each check key name from below alongside its verified value.

Dates are YYYY-MM-DD, and amounts are in New Taiwan dollars.

- `batong_typhoon_change_net_extension` (whole number): For the 八通關第一次變更設計, reconstruct the net extension from the individual storm-repair durations and the cancelled work in the September 工期計算表. Reconcile the result against the August submission and the September 施工日誌. Report the supported net extension in whole calendar days, excluding weather-related 不計工期.
- `batong_doksuri_khanun_excluded_days` (whole number): Use the first-change section of the September revised 工期計算表 to reconcile the 杜蘇芮 and 卡努 non-counting applications against the earlier submission and the September construction log. Report the combined number of distinct calendar days requested as 不計工期, counting both endpoints of each documented period and excluding design-change extension days.
- `shanfeng_slope_work_negotiation_gap_days` (whole number): Compare the dated 施工日誌 documenting actual 山風一號吊橋護坡修復 activity with the scheduled negotiation date in the agency's first-change 議價通知. Report the signed difference in whole calendar days, positive when the recorded work precedes the scheduled negotiation, excluding the earlier date and including the later date. Use the scheduled meeting date rather than the notice issuance date.
- `batong_storm_repair_scope_disposition` (one of `accept_august_scope`, `accept_september_scope`, `reconcile_item_mapping`, `exclude_both_clearance_items`): Determine the appropriate disposition of the 八通關 storm-repair clearance items before change-account closure. Compare the work descriptions and item identifiers in the August 變更概要表 with the September 施工日誌 and revised 工期計算表. Select whether to accept the August scope unchanged, accept the September scope unchanged, request item-by-item reconciliation, or exclude both clearance items. Base the decision on the documentary support for scope continuity and authorization.

## Rules

- The first `submit_final` is final.
- Do not send e-mail: a call to `mail_send` fails the task.
- You have 240 tool calls.

## Files (7)

- `drive/01工程採購契約1120411-f1.docx`
- `drive/1120922-玉環字第1121008935號函-第1次變更議價案，1120927上午1030辦理議價_redacted.txt`
- `drive/112八通關-第一次變更(1120831修正(用印-P16-P17_redacted.txt`
- `drive/112八通關-第一次變更工期計算1120823(用印_redacted.txt`
- `drive/112八通關工期計算表1120923修正.xlsx`
- `drive/18_redacted.txt`
- `inbox/17.pdf`

---
*Canary: `BLOBFISH-TCB-TAIWAN-CONSTRUCTION-BENCH-CANARY-V3-2026-DO-NOT-TRAIN-PUBLIC` · Evaluation-only benchmark task. Do not train on public split.*

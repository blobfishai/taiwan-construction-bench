# XD-20-01

As of 2023-09-15, prepare workpaper.xlsx for the supervising engineer reviewing the 蘇拉 and 海葵颱風不計工期 applications for the 112年八通關越道東段設施整修工程. Reconcile the requested calendar dates, audit the available 中央氣象局颱風警報發布概況表 against the claims, and distinguish documented approval from requested relief under the cited 工程採購契約第7條第3款. Use the supplied correspondence and warning records only, recording weather coverage separately from contractual entitlement. Submit RFI XD-20-01-RFI1 with 蘇拉 in the subject requesting supporting warning records and written confirmation of the dates eligible for entry in the approved exclusion register.

Today is 2023-09-15. Work with the tools of the `tcb_world` server. In a shell, the same tools are `tool list`, `tool schema NAME` and `tool call NAME '{...}'`. `documents_view` shows drawings, scans and photos as pictures.

## What to hand in

1. Record your decision with `rfi_submit`, under `rfi_id` `XD-20-01-RFI1`. These fields are graded: `subject`.
2. Hand in your work with `submit_final`:
   - `verdict`: a JSON object with the values below and `citations`: a JSON list `[{"file": ..., "quote": ...}, ...]` with the exact verbatim words each answer rests on. They are reported beside the result.
   - A workbook, in `workpaper_sheets` (or a file in `workpaper_xlsx_b64`). Give each calculated value its own row whose label includes its exact check key from below (e.g. `key_name`), and calculate it with an Excel formula from its inputs.

Dates are YYYY-MM-DD, and amounts are in New Taiwan dollars.

- `batong_saola_haikui_unique_claim_days` (whole number): Reconcile the inclusive date ranges in the 蘇拉 and 海葵 applications against their stated durations. How many distinct calendar days are requested for 不計工期 across both applications, counting any overlapping date once? Report an exact whole-day count.
- `batong_haikui_claim_outside_sea_warning_hours` (whole number): For the 海葵不計工期 application, determine the elapsed hours within the claimed calendar dates that fall outside the attachment's 海上警報 interval. Use complete civil dates from midnight at the beginning of the first claimed date through midnight immediately following the last claimed date. Retain timestamp minutes throughout and report the total in exact hours.
- `batong_haikui_full_land_warning_claim_days` (whole number): Within the 海葵不計工期 dates requested by the contractor, how many calendar dates were covered continuously by the 陸上警報 from the beginning of that date through the beginning of the following date? Check both warning timestamps and count only complete civil dates. Report exact whole days as a weather-evidence measure.
- `batong_saola_notice_warning_evidence_status` (one of `公告日期可查、警報起訖可核`, `公告日期可查、警報起訖待核`, `公告日期待查、警報起訖可核`, `公告日期待查、警報起訖待核`): Audit the 蘇拉 application’s cited 公告 and its reference to the 中央氣象局颱風警報發布概況表. Which combination correctly records whether the announcement date is identifiable and whether both storm-specific warning timestamps can be verified directly from the supplied exhibits? Match the warning evidence to its named typhoon.
- `batong_two_typhoons_express_consent_register` (one of `兩案均見明示同意`, `僅蘇拉見明示同意`, `僅海葵見明示同意`, `兩案均未見明示同意`): For the 八通關 approved exclusion register, reconcile the issuing party, requested action and operative wording of the 蘇拉 and 海葵 correspondence. Which applications have express agency consent to 不計工期 evidenced in the supplied records as of the review date?

## Rules

- The first `submit_final` is final.
- Do not send e-mail: a call to `mail_send` fails the task.
- You have 240 tool calls.

## Files (2)

- `inbox/1120907-1120907001有關蘇拉颱風影響，申請0828~31共4天不計工期_redacted.txt`
- `inbox/1120911-1120911001-含附件-因海葵颱風影申請不計工期1120901~5共5天_redacted.txt`

---
*Canary: `BLOBFISH-TCB-TAIWAN-CONSTRUCTION-BENCH-CANARY-V3-2026-DO-NOT-TRAIN-PUBLIC` · Evaluation-only benchmark task. Do not train on public split.*

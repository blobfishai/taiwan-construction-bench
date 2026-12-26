# XD-40-01

As of 2026-01-16, you are auditing contractor submittal XD-40-01-SUB1 for the Changliang Campus Perimeter Wall Renovation Project (114年度玉里分院長良園區圍牆整建工程), consisting of a Fubon employer's liability insurance extension endorsement (富邦產物雇主意外責任保險批單), premium receipt (保險費收據), and payment certificate (繳款證明). Extract the governing contract duration, insurance period clauses, policy dates, and endorsement premium directly from the staged contract and endorsement exhibits to compute the required coverage expiry date, extension length, total continuous coverage span, and daily additional premium rate in your workpaper workbook. Under the hospital's documentary acceptance rules for XD-40-01-SUB1, this employer's liability endorsement package may be marked APPROVE only if (a) the extended calendar expiry date satisfies the contract's coverage period, (b) the endorsement number (批單號碼) matches identically across the endorsement, premium receipt, and payment certificate, and (c) the payment certificate is properly executed with collector stamp/details and payment date/time (收費時間); any package failing one or more of these documentary criteria must be marked REJECT.

Today is 2026-01-16. Work with the tools of the `tcb_world` server. In a shell, the same tools are `tool list`, `tool schema NAME` and `tool call NAME '{...}'`. `documents_view` shows drawings, scans and photos as pictures.

## What to hand in

1. Record your decision with `submittal_disposition_set`, under `submittal_id` `XD-40-01-SUB1`. These fields are graded: `disposition`, `statutory_basis`. Valid `disposition` values: `APPROVE`, `REJECT`, `HOLD_FOR_RETEST`.
2. Hand in your work with `submit_final`:
   - `verdict`: a JSON object with the values below and `citations`: a JSON list `[{"file": ..., "quote": ...}, ...]` with the exact verbatim words each answer rests on. They are reported beside the result.
   - A workbook, in `workpaper_sheets` (or a file in `workpaper_xlsx_b64`). Give each calculated value its own row whose label includes its exact check key from below (e.g. `key_name`), and calculate it with an Excel formula from its inputs.

Dates are YYYY-MM-DD, and amounts are in New Taiwan dollars.

- `changliang_required_expiry_date` (date, YYYY-MM-DD): Using the project's reported construction commencement date of 2025-12-19 (民國114年12月19日) together with the contract duration, inclusive start-day rule (第7條), and post-completion insurance coverage period (第13條) extracted from the staged contract, determine the contractually required insurance expiry date (YYYY-MM-DD, calendar-date basis).
- `changliang_endorsement_extension_days` (whole number): From the staged employer's liability insurance endorsement (富邦產物雇主意外責任保險批單), compute the exact number of calendar days added by the endorsement effective period (批單有效期間), measured as the calendar-date difference between the extended expiry date and the original policy expiry date (exact integer days).
- `changliang_continuous_coverage_days` (whole number): From the staged employer's liability insurance endorsement (富邦產物雇主意外責任保險批單), compute the total continuous coverage span in calendar days from the original policy inception date through the extended expiry date (calendar-date difference, exact integer days).
- `changliang_extension_daily_premium_twd` (number, within 0.01): From the staged endorsement and premium receipt, divide the additional endorsement premium (NTD, stated face amount) by the endorsement extension duration in calendar days to obtain the daily additional premium rate in NTD/day, rounded to 2 decimal places.
- `changliang_endorsement_documentary_audit` (one of `approve_all_endorsement_and_receipt_terms`, `reject_number_mismatch_and_blank_receipt`, `reject_coverage_expiry_short_of_contract`, `hold_for_retest_pending_policy_reissue`): Audit submittal XD-40-01-SUB1 against the hospital's three documentary acceptance rules stated in the prompt (extended calendar expiry date vs. contract requirement, exact cross-document endorsement number reconciliation across the endorsement, premium receipt, and payment certificate, and execution of the payment certificate collector/timestamp fields) and select the single governing documentary audit finding and disposition.

## Rules

- The first `submit_final` is final.
- Do not send e-mail: a call to `mail_send` fails the task.
- You have 240 tool calls.

## Files (2)

- `drive/03.工程契約_redacted.txt`
- `drive/2026-01-16_長良-保險-雇主意外險延長期限至1150817_redacted.txt`

---
*Canary: `BLOBFISH-TCB-TAIWAN-CONSTRUCTION-BENCH-CANARY-V3-2026-DO-NOT-TRAIN-PUBLIC` · Evaluation-only benchmark task. Do not train on public split.*

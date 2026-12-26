# XD-07-01

As of 2024-06-21, review the 113年八通關越道東段設施整修工程(開口契約) tender notice before the park activates its 派工 control register. Reconcile the financial authority for cumulative orders, establish the remaining calendar window, and assess whether the published terms support recording an actual commencement date and a fixed dispatch pricing basis. Prepare action-memo.docx with a 決定： line and supporting findings, then submit RFI XD-07-01-RFI1 with 派工 in the subject to resolve outstanding documentary issues.

Today is 2024-06-21. Work with the tools of the `tcb_world` server. In a shell, the same tools are `tool list`, `tool schema NAME` and `tool call NAME '{...}'`. `documents_view` shows drawings, scans and photos as pictures.

## What to hand in

1. Record your decision with `rfi_submit`, under `rfi_id` `XD-07-01-RFI1`. These fields are graded: `subject`.
2. Hand in your work with `submit_final`:
   - `verdict`: a JSON object with the values below and `citations`: a JSON list `[{"file": ..., "quote": ...}, ...]` with the exact verbatim words each answer rests on. They are reported beside the result.
   - A letter, in `deliverable_markdown`. State the decision on a line that begins with `決定：` or `Decision:` (including the exact decision option code from below), and include a summary table or list giving each check key name from below alongside its verified value.

Dates are YYYY-MM-DD, and amounts are in New Taiwan dollars.

- `batong113_cumulative_order_authority` (one of `procurement_amount`, `published_budget`, `signed_terms`, `combined_amount`): For the 113年度東段工程 cumulative dispatch register, reconcile 採購金額, 預算金額, 後續擴充 and the announced award arrangement. Which basis is defensible for authorizing the contractual monetary ceiling from the available evidence?
- `batong113_june_review_remaining_calendar` (whole number): Calculate the remaining calendar window under the published 履約期限 for planning dispatches after the close of the 2024-06-21 review. Exclude the review date, include the announced terminal date, and count all intervening calendar days. Report exact whole 日曆天 without rounding or deductions for holidays.
- `batong113_framework_start_evidence` (one of `公告日起算並以開標日覆核`, `開標日起算並以簽約日備查`, `簽約日起算且實際日期待查`, `審查日起算並以簽約日追認`): Reconcile the announcement date, opening schedule and contractual commencement wording for the 東段 framework. Select the register treatment that correctly identifies the operative commencement event and whether its actual date can be established from the tender record.
- `batong113_order_rate_lock_support` (one of `最低標即足以鎖定派工單價`, `物調幅度即為派工加價標準`, `範本採用即足以確認單價表`, `派工單價及物調適用條件待核`): For valuation of dispatches under the 113年度東段 framework, reconcile 決標方式, the declaration concerning the latest contract template and the published 物價指數調整價金 provision. Determine which pricing instruction the available records substantiate for the dispatch register, distinguishing contractual item rates from adjustment conditions.

## Rules

- The first `submit_final` is final.
- Do not send e-mail: a call to `mail_send` fails the task.
- You have 240 tool calls.

## Files (1)

- `drive/公開招標資訊_redacted.txt`

---
*Canary: `BLOBFISH-TCB-TAIWAN-CONSTRUCTION-BENCH-CANARY-V3-2026-DO-NOT-TRAIN-PUBLIC` · Evaluation-only benchmark task. Do not train on public split.*

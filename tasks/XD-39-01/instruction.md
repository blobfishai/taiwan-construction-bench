# XD-39-01

As of 2025-12-29, you are reviewing the contractor's first submittal (filed 2025-12-18 under 鑫榮圍字第1141218001號) of the Construction and Quality Plan (施工及品質計畫) and Occupational Safety and Health Management Plan (職業安全衛生管理計畫) for the 114年度玉里分院長良園區圍牆整建工程 on behalf of the procuring agency (臺北榮民總醫院玉里分院). Audit the submitted plans directly against the project specification (補充施工說明書) and procurement contract (採購契約書) regarding site-staffing non-concurrency rules, required dedicated personnel headcount, heat-stress and workplace environmental monitoring coverage, plan scope exclusions, and the contract's retention-rate escalation for major occupational safety and health violations. Deliver your formal review determination in action-memo.docx and record the submittal disposition for submittal ID XD-39-01-SUB1.

Today is 2025-12-29. Work with the tools of the `tcb_world` server. In a shell, the same tools are `tool list`, `tool schema NAME` and `tool call NAME '{...}'`. `documents_view` shows drawings, scans and photos as pictures.

## What to hand in

1. Record your decision with `submittal_disposition_set`, under `submittal_id` `XD-39-01-SUB1`. These fields are graded: `disposition`, `statutory_basis`. Valid `disposition` values: `APPROVE`, `REJECT`, `HOLD_FOR_RETEST`.
2. Hand in your work with `submit_final`:
   - `verdict`: a JSON object with the values below and `citations`: a JSON list `[{"file": ..., "quote": ...}, ...]` with the exact verbatim words each answer rests on. They are reported beside the result.
   - A letter, in `deliverable_markdown`. State the decision on a line that begins with `決定：` or `Decision:` (including the exact decision option code from below), and include a summary table or list giving each check key name from below alongside its verified value.

Dates are YYYY-MM-DD, and amounts are in New Taiwan dollars.

- `changliang_dual_hat_plan_disposition` (one of `approve_as_submitted`, `reject_for_revision`, `hold_for_field_retest`): Based on the project specification (補充施工說明書 拾、一) and the contractor's 2025-12-18 submitted plans (施工及品質計畫 and 職業安全衛生管理計畫), what is the required review disposition for submittal XD-39-01-SUB1 as of 2025-12-29?
- `changliang_dedicated_staff_headcount` (whole number): Under 補充施工說明書 拾、一 (相關工程人員設置規定), what is the total headcount (in 名, exact integer) of contractor site-engineering personnel positions explicitly designated as 不得兼任 (non-concurrent)?
- `changliang_major_osha_violation_retention_pct` (whole number): Under 採購契約書 第5條(一)2.(3) and (7), if the contractor commits a major violation of occupational safety and health regulations (違反勞安或環保規定且情節重大者), to what percentage (integer %, e.g. 10 for 10%) of each progress payment may the agency raise the retention rate using the contract's stated default multiplier?
- `changliang_heat_monitoring_plan_status` (one of `onsite_wbgt_thresholds_defined`, `weather_index_only_no_monitoring`, `heat_prevention_entirely_omitted`): How does the submitted 職業安全衛生管理計畫 (參、四、十一、十二) address high-temperature heat-illness prevention (高溫/中暑/熱指數) and workplace hazardous-environment monitoring (有害作業環境之採樣策略規劃及監測)?
- `changliang_plan_inapplicable_items_count` (whole number): In Section 參、計畫項目 (items 一 through 十六) of the submitted 職業安全衛生管理計畫, how many numbered plan items are explicitly marked as 「本案無此情形」 (exact integer count)?

## Rules

- The first `submit_final` is final.
- Do not send e-mail: a call to `mail_send` fails the task.
- You have 240 tool calls.

## Files (5)

- `drive/03.工程契約_redacted.txt`
- `drive/19.施工規範(merger)_redacted.txt`
- `drive/施工及品質計畫1218_redacted.txt`
- `drive/職安計畫1218_redacted.txt`
- `inbox/1141218-1141218001號-檢送計劃書.docx`

---
*Canary: `BLOBFISH-TCB-TAIWAN-CONSTRUCTION-BENCH-CANARY-V3-2026-DO-NOT-TRAIN-PUBLIC` · Evaluation-only benchmark task. Do not train on public split.*

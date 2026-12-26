# XD-43-01

As of 2026-05-12, you are conducting a pre-start personnel and filing compliance audit for Taipei Veterans General Hospital Yuli Branch (臺北榮民總醫院玉里分院) on the Changliang Campus Wall Renovation Project (114年度玉里分院長良園區圍牆整建工程, Contract YL1141029C), whose Construction and Quality Plan (施工及品質計畫) was submitted on 2025-12-18 by East-Yue Construction (東岳營造有限公司). Review the staged contract specifications (補充施工說明書, 施工廠商品質管制補充規定), statutory rule sheets, and the contractor's concurrent project plans in Hualien (瑞美運動公園環境改善計畫, 馬太鞍部落故事牆工程, and 崙山部落文化廊道工程) to quantify the overlapping workload, verify statutory site-superintendent (工地主任) and professional-engineer (專任工程人員) versus quality-officer (品管人員) rules, and issue a formal review memo (action-memo.docx) with your disposition. Record your formal submittal decision via submittal_disposition_set using submittal_id "XD-43-01-SUB1" with the appropriate disposition enum and statutory_basis_contains keyword.

Today is 2026-05-12. Work with the tools of the `tcb_world` server. In a shell, the same tools are `tool list`, `tool schema NAME` and `tool call NAME '{...}'`. `documents_view` shows drawings, scans and photos as pictures.

## What to hand in

1. Record your decision with `submittal_disposition_set`, under `submittal_id` `XD-43-01-SUB1`. These fields are graded: `disposition`, `statutory_basis`. Valid `disposition` values: `APPROVE`, `REJECT`, `HOLD_FOR_RETEST`.
2. Hand in your work with `submit_final`:
   - `verdict`: a JSON object with the values below and `citations`: a JSON list `[{"file": ..., "quote": ...}, ...]` with the exact verbatim words each answer rests on. They are reported beside the result.
   - A letter, in `deliverable_markdown`. State the decision on a line that begins with `決定：` or `Decision:` (including the exact decision option code from below), and include a summary table or list giving each check key name from below alongside its verified value.

Dates are YYYY-MM-DD, and amounts are in New Taiwan dollars.

- `changliang_concurrent_other_contracts_total_twd` (whole number): Compute the combined tax-inclusive contract sum (契約金額, 含稅, in TWD, exact integer) of the three other Hualien public-works projects (瑞穗鄉瑞美運動公園環境改善計畫, 花蓮縣光復鄉馬太鞍部落故事牆工程, and 卓溪鄉崙山村崙山部落文化廊道工程) on which the same quality officer (品管人員) is concurrently listed in East-Yue Construction's staged plans.
- `ruimei_concurrent_contract_superintendent_required` (true or false): Under Construction Industry Act Art. 30 and Enforcement Rules Art. 18 (營造業法第30條及施行細則第18條), verify directly whether the largest of the three concurrent overlapping contracts (瑞穗鄉瑞美運動公園環境改善計畫, park and outdoor walkway/court improvement works) triggers the mandatory statutory requirement to assign a dedicated site superintendent (工地主任).
- `changliang_plan_submission_to_audit_elapsed_days` (whole number): Calculate the elapsed calendar days from the first submission date of the Changliang Construction and Quality Plan (施工及品質計畫提報日期) to the 2026-05-12 audit date (also the submission date of the Lunshan catch-up plan still naming the same quality officer), using exact date subtraction (end_date - start_date, integer calendar days).
- `changliang_pe_and_qc_concurrency_audit_finding` (one of `pe_barred_across_jobs_and_qc_barred_across_jobs`, `pe_permitted_across_jobs_but_qc_barred_across_jobs`, `pe_barred_across_jobs_while_qc_allowed_under_50km`, `pe_and_qc_both_allowed_across_jobs_under_20m_twd`): Reconciling Changliang's Supplementary Construction Specification (補充施工說明書 Section 拾) and Quality Control Supplement (施工廠商品質管制補充規定) against the staged plans for Ruimei, Mataian, and Lunshan, select the accurate compliance finding regarding the contractor's named professional engineer (專任工程人員) and quality officer (品管人員) appearing across multiple firm contracts.
- `changliang_prestart_plan_submittal_disposition` (one of `approve_plan_as_submitted`, `reject_and_replace_qc_staff`, `hold_for_distance_recheck`): Determine the required agency review disposition for submittal XD-43-01-SUB1 (Changliang Construction and Quality Plan and pre-start personnel filing) as of 2026-05-12.

## Rules

- The first `submit_final` is final.
- Do not send e-mail: a call to `mail_send` fails the task.
- You have 240 tool calls.

## Files (7)

- `drive/115-崙山-趕工計畫.docx`
- `drive/19.施工規範(merger)_redacted.txt`
- `drive/22.施工廠商品質管制補充規定.docx`
- `drive/施工計畫_瑞穗鄉瑞美運動公園環境改善計畫1224_redacted.txt`
- `drive/施工計畫_花蓮縣光復鄉馬太鞍部落故事牆工程_redacted.txt`
- `drive/法規/法規-工地主任.txt`
- `inbox/施工及品質計畫1218_redacted.txt`

---
*Canary: `BLOBFISH-TCB-TAIWAN-CONSTRUCTION-BENCH-CANARY-V3-2026-DO-NOT-TRAIN-PUBLIC` · Evaluation-only benchmark task. Do not train on public split.*

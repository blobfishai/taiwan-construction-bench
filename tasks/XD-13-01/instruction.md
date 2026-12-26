# XD-13-01

As of 2026-05-31, prepare a Traditional Chinese action letter (action-memo.docx) for the 114年度玉里分院長良園區圍牆整建工程 reviewing whether the 外包工項 and March 工程日誌 establish the scope of 分包 or 轉包 under the contract’s definition. Reconcile the hired excavator classifications, concurrent machine and labour records, and the 200型 first-valuation discrepancy, distinguishing recorded resource use from contractual performance by another contractor. Submit a boq_ledger_adjust proposal for XD-13-01-ADJ1 using field amount for the unsigned 未稅 contract-rate value of the difference between March 200型 logged hours and 本期估驗 hours, identifying 200型 in statutory_basis and explaining the supporting records. State the recommended disposition on a dedicated 決定： line and identify the evidence needed to resolve the performance boundary.

Today is 2026-05-31. Work with the tools of the `tcb_world` server. In a shell, the same tools are `tool list`, `tool schema NAME` and `tool call NAME '{...}'`. `documents_view` shows drawings, scans and photos as pictures.

## What to hand in

1. Record your decision with `boq_ledger_adjust`, under `item_code` `XD-13-01-ADJ1`. These fields are graded: `field`, `proposed_value`, `statutory_basis`.
2. Hand in your work with `submit_final`:
   - `verdict`: a JSON object with the values below and `citations`: a JSON list `[{"file": ..., "quote": ...}, ...]` with the exact verbatim words each answer rests on. They are reported beside the result.
   - A letter, in `deliverable_markdown`. State the decision on a line that begins with `決定：` or `Decision:` (including the exact decision option code from below), and include a summary table or list giving each check key name from below alongside its verified value.

Dates are YYYY-MM-DD, and amounts are in New Taiwan dollars.

- `changliang_unmatched_excavator_class_hours` (whole number): Across the March 工程日誌, how many excavator hours belong to machine classifications without an identical numerical model designation among the excavator items in the 第一期估驗明細表? Reconcile both 主體設施工程 and 雜項工程, excluding trucks and entries expressed in days. Report exact whole hours.
- `changliang_mixed_fleet_labour_dates_hours` (whole number): For the March 分包 scope review, isolate dates on which the 工程日誌 records 點工 and more than one distinct excavator model. What is the combined excavator operating time on those dates? Include every separately recorded excavator entry once, regardless of repeated 點工 entries, and exclude road vehicles. Report exact whole machine-hours.
- `changliang_fence_haul_linked_labour_hours` (whole number): In 外包工項-長良, reconcile the dated 圍籬載運(瑞美-長良) entries with the separately recorded 點工 entries. How many explicitly documented 點工 hours fall on dates that also contain both fence transport and excavator attendance? Report exact whole labour-hours without converting excavator days or transport trips.
- `changliang_200_logged_valuation_review_twd` (whole number): What unsigned 未稅 amount should be entered in the 200型 discrepancy review ledger for the difference between all March 怪手200 logged hours and the 雜項工程 本期估驗 quantity? Use the corresponding main-contract hourly rate, reconcile the 數量計算表 expression against its quantity total and the 估驗明細表, and report exact whole TWD. This is a reconciliation amount only, without determining a subcontract purchase price or payment entitlement.
- `changliang_hired_resources_performance_finding` (one of `認列專業分包並確認履約範圍`, `認定主要部分轉包並移送處理`, `保留履約定性並補查分工事證`, `認列全部自辦並結束外包審查`): Which disposition is supported as of the review date by the contract’s 分包 definition, the two hired-work lists, and the first-valuation machine records? Assess whether the papers establish who undertook a defined contractual portion, whether the principal work was transferred, and whether the logged resources establish the contractor’s own performance. Use the selected disposition verbatim on the 決定： line.

## Rules

- The first `submit_final` is final.
- Do not send e-mail: a call to `mail_send` fails the task.
- You have 240 tool calls.

## Files (4)

- `drive/外包工項-長良.xlsx`
- `drive/掃描部分-長良契約書-第1-7條_redacted.txt`
- `drive/第一期估驗-修.xlsx`
- `drive/長良-3月各工項.xlsx`

---
*Canary: `BLOBFISH-TCB-TAIWAN-CONSTRUCTION-BENCH-CANARY-V3-2026-DO-NOT-TRAIN-PUBLIC` · Evaluation-only benchmark task. Do not train on public split.*

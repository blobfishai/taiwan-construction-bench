# XD-27-01

As of 2019-02-21, you are reviewing the First Change Order (第一次契約變更設計) submission for the 107年度山風一號吊橋及周邊設施整修工程 (Shanfeng No. 1 Suspension Bridge and Surrounding Facilities Renovation Project). Audit the staged budget summary table (3.預算彙整總表.pdf), change-order statistics table (4.統計表_redacted.txt), and itemized change overview table (5.概要表_redacted.txt) to reconcile the reported change-order ratios, base-amount discrepancy, design-unit attributable absolute-value change total, and contract-to-itemized net difference in workpaper.xlsx. After completing your reconciliation, record the unitemized contract-to-itemized difference for 壹.發包工作費 in the BOQ ledger using boq_ledger_adjust with item_code XD-27-01-ADJ1, field amount, and a statutory_basis citing 契約變更.

Today is 2019-02-21. Work with the tools of the `tcb_world` server. In a shell, the same tools are `tool list`, `tool schema NAME` and `tool call NAME '{...}'`. `documents_view` shows drawings, scans and photos as pictures.

## What to hand in

1. Record your decision with `boq_ledger_adjust`, under `item_code` `XD-27-01-ADJ1`. These fields are graded: `field`, `proposed_value`, `statutory_basis`.
2. Hand in your work with `submit_final`:
   - `verdict`: a JSON object with the values below and `citations`: a JSON list `[{"file": ..., "quote": ...}, ...]` with the exact verbatim words each answer rests on. They are reported beside the result.
   - A workbook, in `workpaper_sheets` (or a file in `workpaper_xlsx_b64`). Give each calculated value its own row whose label includes its exact check key from below (e.g. `key_name`), and calculate it with an Excel formula from its inputs.

Dates are YYYY-MM-DD, and amounts are in New Taiwan dollars.

- `shanfeng_signed_contract_addition_ratio_pct` (number, within 0.01): Verify directly from 3.預算彙整總表.pdf and 4.統計表_redacted.txt the cumulative addition ratio for 壹.發包工作費 using 歷次契約變更加帳累計 divided by the signed contract amount 契約簽訂後預算(發包)金額 (excluding 間接工程費), expressed as a percentage rounded half up to 2 decimal places (e.g., 2.99 for 2.99%).
- `shanfeng_budget_vs_signed_base_gap_twd` (whole number): Compute the exact integer TWD difference between the pre-award budget figure labeled 原契約金額 in 3.預算彙整總表.pdf (原預算 in 4.統計表_redacted.txt) and the signed contract amount 契約簽訂後預算(發包)金額 for 壹.發包工作費, on the same basis as the staged tables.
- `shanfeng_design_fault_abs_change_twd` (whole number): From 5.概要表_redacted.txt, compute the sum of the absolute values (增加金額與減少金額絕對值合計, in exact integer TWD on the same basis as the table) of all change-order items whose 責任歸屬 is assigned to 設計單位 (items 壹.一.6, 壹.一.28, 壹.一.39, and 壹.一.44).
- `shanfeng_contract_vs_itemized_gap_twd` (whole number): Reconcile the contract-level net change for 壹.發包工作費 (歷次契約變更加、減帳淨值 in 3.預算彙整總表.pdf and 4.統計表_redacted.txt) against the net sum of all ten itemized direct-work entries in 5.概要表_redacted.txt (water-soil conservation review items plus design-unit items), and compute the unitemized difference in exact integer TWD.
- `shanfeng_change_order_audit_ruling` (one of `correct_ratio_base_and_confirm_within_limits`, `reject_change_order_for_exceeding_cap_limits`, `approve_summary_ratio_as_submitted_no_change`, `require_open_retender_for_new_item_addition`): Based strictly on the staged Change Order #1 documents (3.預算彙整總表.pdf, 4.統計表_redacted.txt, and 5.概要表_redacted.txt), select the appropriate audit disposition regarding the summary table's reported change-order ratio base and compliance with the documented 50% addition cap and 5% design-fault threshold.

## Rules

- The first `submit_final` is final.
- Do not send e-mail: a call to `mail_send` fails the task.
- You have 240 tool calls.

## Files (4)

- `drive/1080211展發1080102-107山風一號橋 議定書_redacted.txt`
- `drive/5.概要表_redacted.txt`
- `inbox/3.預算彙整總表.pdf`
- `inbox/4.統計表_redacted.txt`

---
*Canary: `BLOBFISH-TCB-TAIWAN-CONSTRUCTION-BENCH-CANARY-V3-2026-DO-NOT-TRAIN-PUBLIC` · Evaluation-only benchmark task. Do not train on public split.*

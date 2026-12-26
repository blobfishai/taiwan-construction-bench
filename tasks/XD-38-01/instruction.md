# XD-38-01

As of 2019-09-24, you are the supervising licensed civil engineer reviewing partial completion submittal XD-38-01-SUB1 (107山風吊橋部分工程竣工報告) for the 107年度山風一號吊橋及周邊設施整修工程 under Yushan National Park Headquarters (玉山國家公園管理處). Reconcile the contractor's reported completion of BOQ Item 31 (地錨荷重計安裝與量測) and the ground-anchor items against the 3rd payment valuation (1080805-107山風吊橋-第3次估驗(預付款).xlsx), the partial acceptance drawings (20190916-新設吊橋部分驗收圖說_redacted.txt), and the monitoring facility plan scan (20190923094113.pdf). Prepare an audit workbook (workpaper.xlsx) quantifying the unbilled load-cell direct construction cost, the count of cumulatively valued ground anchors lacking acceptance tests, and the calendar-day lag between the 3rd payment valuation and the monitoring plan date, then record your disposition for submittal XD-38-01-SUB1 with its contract/drawing monitoring basis (監測).

Today is 2019-09-24. Work with the tools of the `tcb_world` server. In a shell, the same tools are `tool list`, `tool schema NAME` and `tool call NAME '{...}'`. `documents_view` shows drawings, scans and photos as pictures.

## What to hand in

1. Record your decision with `submittal_disposition_set`, under `submittal_id` `XD-38-01-SUB1`. These fields are graded: `disposition`, `statutory_basis`. Valid `disposition` values: `APPROVE`, `REJECT`, `HOLD_FOR_RETEST`.
2. Hand in your work with `submit_final`:
   - `verdict`: a JSON object with the values below and `citations`: a JSON list `[{"file": ..., "quote": ...}, ...]` with the exact verbatim words each answer rests on. They are reported beside the result.
   - A workbook, in `workpaper_sheets` (or a file in `workpaper_xlsx_b64`). Give each calculated value its own row whose label includes its exact check key from below (e.g. `key_name`), and calculate it with an Excel formula from its inputs.

Dates are YYYY-MM-DD, and amounts are in New Taiwan dollars.

- `unbilled_load_cell_direct_cost_twd` (whole number): Reconcile the quantity of 地錨荷重計安裝與量測 (BOQ Item 31 in the 3rd payment valuation / Item 23 in the 2019-09-24 部分工程竣工報告) reported complete against the cumulative quantity valued in the 3rd payment valuation (第3次估驗單), and compute the remaining unbilled direct construction cost (直接施工費, 未含間接工程費及營業稅, in TWD, exact integer) using the contract unit price (合約單價).
- `payapp3_anchors_lacking_acceptance_test_count` (whole number): Audit the four prestressed ground-anchor line items (BOQ Items 17 through 20: F-60T*L40m, F-60T*L30m, F-30T*L35m, and F-30T*L25m) in the 3rd payment valuation (第3次估驗單, 2019-08-08) and compute the total cumulative quantity (以前完成數量 + 本期完成數量, in 支, exact integer) of ground anchors valued while still noted as lacking acceptance tests (驗收性未做).
- `monitoring_plan_post_payapp3_lag_days` (whole number): Compute the elapsed calendar days (exact integer, end date minus start date) from the 3rd payment valuation date (估驗日期 in 第3次估驗單, when load cells were already noted as installed without a test report) to the date of the monitoring facility plan scan (20190923094113.pdf, 監測設施計晝書).
- `partial_completion_monitoring_submittal_disposition` (one of `approve_partial_completion`, `hold_for_monitoring_report`, `reject_and_remove_load_cells`): Determine the proper engineering supervision disposition as of 2019-09-24 for partial completion submittal XD-38-01-SUB1 (部分工程竣工報告) given the documented load-cell installation, missing test/monitoring reports, monitoring plan timing, and drawing monitoring requirements.

## Rules

- The first `submit_final` is final.
- Do not send e-mail: a call to `mail_send` fails the task.
- You have 240 tool calls.

## Files (4)

- `drive/1080805-107山風吊橋-第3次估驗(預付款).xlsx`
- `drive/20190916-新設吊橋部分驗收圖說_redacted.txt`
- `drive/20190923094113.pdf`
- `inbox/107山風吊橋部分工程竣工報告.docx`

---
*Canary: `BLOBFISH-TCB-TAIWAN-CONSTRUCTION-BENCH-CANARY-V3-2026-DO-NOT-TRAIN-PUBLIC` · Evaluation-only benchmark task. Do not train on public split.*

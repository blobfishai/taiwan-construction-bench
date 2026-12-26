# XD-29-01

As of 2019-08-08, you are the senior licensed civil engineer auditing the 3rd progress payment request (第3次估驗請款單) for the 107年度山風一號吊橋及周邊設施整修工程 (contract 107-d08, Yushan National Park Headquarters). Cross-check the 3rd payment request workbook against the construction contract (工程採購契約 Article 5), the incorporated 2017-10-30 Advance Payment Regulations (內政部營建署暨所屬各機關工程預付款作業規定), and the November 2018 Advance Payment Use Plan (預付款使用計畫書) to reconcile the prior cumulative advance payment base, the 50% advance-guarantee release threshold, the contract VAT increase between the original schedule and the 3rd claim schedule, the statutory tax-exclusive original contract sales base, and the proper audit disposition for this payment request. Prepare workpaper.xlsx with live formulas for all computed figures and record the advance-payment overstatement variance in the BOQ ledger under item code XD-29-01-ADJ1 (field: amount) citing the governing advance-payment regulation.

Today is 2019-08-08. Work with the tools of the `tcb_world` server. In a shell, the same tools are `tool list`, `tool schema NAME` and `tool call NAME '{...}'`. `documents_view` shows drawings, scans and photos as pictures.

## What to hand in

1. Record your decision with `boq_ledger_adjust`, under `item_code` `XD-29-01-ADJ1`. These fields are graded: `field`, `proposed_value`, `statutory_basis`.
2. Hand in your work with `submit_final`:
   - `verdict`: a JSON object with the values below and `citations`: a JSON list `[{"file": ..., "quote": ...}, ...]` with the exact verbatim words each answer rests on. They are reported beside the result.
   - A workbook, in `workpaper_sheets` (or a file in `workpaper_xlsx_b64`). Give each calculated value its own row whose label includes its exact check key from below (e.g. `key_name`), and calculate it with an Excel formula from its inputs.

Dates are YYYY-MM-DD, and amounts are in New Taiwan dollars.

- `shanfeng107_advance_base_overstatement_twd` (whole number): Compute the overstatement (in TWD, tax-inclusive 含稅, exact integer) of the prior cumulative advance payment (以前累計工程預付款) entered on 請款單(第3次) compared against the 30% contract advance payment cap requested in 預付款使用計畫書-107山風.docx.
- `shanfeng107_guarantee_half_release_threshold_twd` (whole number): Based on the 30% contract advance payment amount in 預付款使用計畫書-107山風.docx and Provision 8 of 內政部營建署暨所屬各機關工程預付款作業規定, compute the minimum cumulative advance repayment amount (in TWD, tax-inclusive 含稅, exact integer) required before the contractor may apply to release 50% of its advance-payment guarantee liability.
- `shanfeng107_revised_vs_orig_vat_delta_twd` (whole number): Compute the increase (in TWD, exact integer) in the Item 七 加值型營業稅 contract amount shown on 估驗單(第3次) relative to the original contract Item 七 加值型營業稅 amount in 預付款使用計畫書-107山風.docx, evidencing a contract-sum increase relevant to advance recovery under Provision 10.
- `shanfeng107_contract_tax_excl_base_twd` (whole number): Applying the Value-added and Non-value-added Business Tax Act §10 and Enforcement Rules §32-1 (營業稅法施行細則第32條之1) to the original tax-inclusive contract price in 預付款使用計畫書-107山風.docx, compute the tax-exclusive sales base (未稅銷售額, in TWD, rounded half up to the nearest integer).
- `shanfeng107_claim3_advance_audit_disposition` (one of `return_for_advance_base_correction`, `approve_claim3_payment_as_submitted`, `release_full_advance_guarantee_now`, `waive_retention_and_settle_final_pay`): Select the appropriate contract-administration disposition for the 2019-08-08 3rd payment request under Contract Article 5(1)2(1)F and the incorporated Advance Payment Regulations.

## Rules

- The first `submit_final` is final.
- Do not send e-mail: a call to `mail_send` fails the task.
- You have 240 tool calls.

## Files (5)

- `drive/01工程採購契約-國家公園1070108-0622-107山風.docx`
- `drive/1080805-107山風吊橋-第3次估驗(預付款).xlsx`
- `drive/34內政部營建署暨所屬各機關發包工程預付款作業規定1061030.docx`
- `drive/法規/法規-營業稅.txt`
- `inbox/預付款使用計畫書-107山風.docx`

---
*Canary: `BLOBFISH-TCB-TAIWAN-CONSTRUCTION-BENCH-CANARY-V3-2026-DO-NOT-TRAIN-PUBLIC` · Evaluation-only benchmark task. Do not train on public split.*

# XD-09-01

As of 2023-06-02, review the 決標後工程預算書 for the 112年八通關越道東段設施整修工程 before the adjusted prices are accepted for contracting. Reconcile the 黃麻吊橋 unit-price breakdown and the 品管費、職業安全衛生管理費、承包商管理費及利潤、營造綜合保險 entries against the 詳細價目表 and 第八節 of the 投標須知. Prepare workpaper.xlsx with traceable calculations, distinguish percentage discrepancies from contractual pricing compliance, and identify any supporting records still needed. Submit the signed adjustment relative to the rounded percentage allowance for 承包商管理費及利潤 through boq_ledger_adjust using item_code XD-09-01-ADJ1, field amount, the calculated difference as proposed_value, and a statutory_basis containing 承包商管理費及利潤 that explains the reconciliation.

Today is 2023-06-02. Work with the tools of the `tcb_world` server. In a shell, the same tools are `tool list`, `tool schema NAME` and `tool call NAME '{...}'`. `documents_view` shows drawings, scans and photos as pictures.

## What to hand in

1. Record your decision with `boq_ledger_adjust`, under `item_code` `XD-09-01-ADJ1`. These fields are graded: `field`, `proposed_value`, `statutory_basis`.
2. Hand in your work with `submit_final`:
   - `verdict`: a JSON object with the values below and `citations`: a JSON list `[{"file": ..., "quote": ...}, ...]` with the exact verbatim words each answer rests on. They are reported beside the result.
   - A workbook, in `workpaper_sheets` (or a file in `workpaper_xlsx_b64`). Give each calculated value its own row whose label includes its exact check key from below (e.g. `key_name`), and calculate it with an Excel formula from its inputs.

Dates are YYYY-MM-DD, and amounts are in New Taiwan dollars.

- `batong_huangma_bridge_embedded_site_cost` (whole number): For 黃麻一號、二號吊橋橋板更新 item 4.1, reconcile the detailed BOQ price with its 單價分析表. Calculate the combined 未稅 amount attributable to 高山人工搬運費、施工費、伙食費 and 工作期間相關安全措施費用 by removing the demolition, timber, hardware and machinery components from the BOQ price. Verify against the corresponding component extensions and report NTD per 式, rounded half up to whole dollars.
- `batong_safety_quality_build_up_spread` (whole number): Rebuild 貳工程品質管制作業費 and 參職業安全衛生管理費 from their respective quantity and unit-price rows in the 單價分析表. Compare the two percentage annotations in the 詳細價目表 and report the signed difference between the reconstructed amounts, 參 less 貳, in 未稅 NTD per 式. Round each reconstructed total half up to whole dollars before comparison.
- `batong_insurance_annotated_rate_variance` (whole number): For 伍營造綜合保險, calculate the signed variance of the adjusted 未稅 amount from the allowance indicated by its own percentage annotation against 詳細價目表基數 A. Round the percentage-derived allowance half up to whole NTD before subtracting it from the listed insurance amount. Report the signed variance in NTD and distinguish this arithmetic comparison from verification of the contractual insurance price.
- `batong_profit_balancing_adjustment` (whole number): Determine the 未稅 amount available for 肆承包商管理費及利潤 by reconciling the 含稅發包工程費總計 with the recorded 營業稅, direct works, quality, safety and insurance amounts. Cross-check the residual against the listed 肆 amount. Report the signed adjustment required relative to the 肆 percentage annotation on direct works, taking the residual less the percentage-derived allowance rounded half up to whole NTD. Exclude 自辦工程 and express the adjustment in whole NTD.
- `batong_safety_insurance_pricing_evidence` (one of `職安可驗證，保險可驗證`, `職安待補證，保險可驗證`, `職安待補證，保險待補證`, `職安可驗證，保險待補證`): Apply 第八節簽訂契約 of the 投標須知 to the adjusted 參職業安全衛生管理費 and 伍營造綜合保險 entries. For each item, decide whether the staged records establish compliance of its actual adjusted 未稅 contract price with the applicable pricing provisions. Select the combined finding and document the relevant adjustment basis, exceptions and any missing price evidence in the workbook. 可驗證 means the supplied evidence establishes compliance, and 待補證 means additional evidence is needed.

## Rules

- The first `submit_final` is final.
- Do not send e-mail: a call to `mail_send` fails the task.
- You have 240 tool calls.

## Files (2)

- `drive/02工程採購投標須知1110513-f1_redacted.txt`
- `drive/112八通關-工程預算書1120602(決標後調價-R.xlsx`

---
*Canary: `BLOBFISH-TCB-TAIWAN-CONSTRUCTION-BENCH-CANARY-V3-2026-DO-NOT-TRAIN-PUBLIC` · Evaluation-only benchmark task. Do not train on public split.*

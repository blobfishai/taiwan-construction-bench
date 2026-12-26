# XD-49-01

As of 2024-01-26, you are the senior civil engineer auditing the pre-issuance settlement package for the Yushan National Park project 112年八通關越道東段設施整修工程 (contract no. 玉工契字第112-d10號) before the agency issues the final settlement and acceptance certificate (結算驗收證明書). Reconcile the stamped settlement table (結算明細表), the revised completion report (工程竣工報告), the Dafen Hut (大分山屋) material-hauling milestone correspondence, and the agency deduction memo (扣款項目-沈.docx) to build workpaper.xlsx verifying the settlement increase, omitted-work and insurance reductions, VAT adjustment, and milestone liquidated-damages rate exposure. Submit RFI XD-49-01-RFI1 addressing the settlement (結算) reconciliation issues that require agency confirmation prior to certificate issuance.

Today is 2024-01-26. Work with the tools of the `tcb_world` server. In a shell, the same tools are `tool list`, `tool schema NAME` and `tool call NAME '{...}'`. `documents_view` shows drawings, scans and photos as pictures.

## What to hand in

1. Record your decision with `rfi_submit`, under `rfi_id` `XD-49-01-RFI1`. These fields are graded: `subject`.
2. Hand in your work with `submit_final`:
   - `verdict`: a JSON object with the values below and `citations`: a JSON list `[{"file": ..., "quote": ...}, ...]` with the exact verbatim words each answer rests on. They are reported beside the result.
   - A workbook, in `workpaper_sheets` (or a file in `workpaper_xlsx_b64`). Give each calculated value its own row whose label includes its exact check key from below (e.g. `key_name`), and calculate it with an Excel formula from its inputs.

Dates are YYYY-MM-DD, and amounts are in New Taiwan dollars.

- `batong_net_settlement_increase_over_original_twd` (whole number): Net tax-inclusive (含稅) settlement increase (in TWD, exact integer) of the final settled total (結算結果 壹至陸合計) over the original contract price (契約金額) recorded in the 112年八通關越道東段設施整修工程 settlement table (結算明細表).
- `batong_omitted_works_and_insurance_pretax_reduction_twd` (whole number): Total pre-tax (未稅) reduction (in TWD, positive exact integer) between the post-second-change contract subtotal (原契約（經第2次變更後） 壹至伍合計) and the settled pre-tax subtotal (結算結果 壹至伍合計) in 結算明細表, reflecting the two omitted Jiaxing (佳心駐在所) items (3.1 and 3.2), proportional indirect-fee adjustments (貳至肆), and the construction insurance (營造綜合保險, 伍) deduction.
- `batong_settlement_vat_reduction_twd` (whole number): Reduction in 5% business tax (營業稅, item 陸) (in TWD, positive exact integer) from the post-second-change contract column (原契約（經第2次變更後）) to the settlement column (結算結果) in 結算明細表.
- `batong_milestone_rate_conflict_penalty_gap_twd` (whole number): Absolute dollar gap (in TWD, exact integer) between the 15-day Dafen Hut (大分山屋(42.3k)) material-hauling milestone liquidated damages calculated on the original contract price (契約金額, 含稅) using the daily rate stated in agency letter 玉環字第1121010236號函 versus the daily rate recorded in the agency deduction memo 扣款項目-沈.docx.
- `batong_settlement_deduction_audit_disposition` (one of `issue_certificate_as_drafted`, `hold_for_ld_rate_and_date_audit`, `waive_all_milestone_penalties`, `reject_settlement_boq_totals`): Recommended contract-administration disposition as of 2024-01-26 prior to issuing the final settlement and acceptance certificate (結算驗收證明書) for 112年八通關越道東段設施整修工程 after auditing 結算明細表, 工程竣工報告, the milestone correspondence, and 扣款項目-沈.docx.

## Rules

- The first `submit_final` is final.
- Do not send e-mail: a call to `mail_send` fails the task.
- You have 240 tool calls.

## Files (5)

- `drive/1121029-1121029001-大分山屋(42.3K)施工材料已於1121029全數搬運至施工現場_redacted.txt`
- `drive/1121031-玉環字第1121010236號函-有關工程採購契約條款補充規定第五點變更事宜，詳如說明，請查照_redacted.txt`
- `drive/1121218竣工報告-1121228修正.docx`
- `drive/2024-01-26_112八通關-結算明細1130217(用印final_redacted.txt`
- `drive/扣款項目-沈.docx`

---
*Canary: `BLOBFISH-TCB-TAIWAN-CONSTRUCTION-BENCH-CANARY-V3-2026-DO-NOT-TRAIN-PUBLIC` · Evaluation-only benchmark task. Do not train on public split.*

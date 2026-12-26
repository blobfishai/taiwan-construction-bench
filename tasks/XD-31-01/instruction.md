# XD-31-01

As of 2024-12-31, you are performing a year-end contract-ceiling and dispatch cost-control workbook review for Yushan National Park Headquarters' open-end repair procurement, 113年八通關越道東段設施整修工程(開口契約) (Case No. 113-d02). Using the staged public tender notice (公開招標資訊_redacted.txt) and the Taiwan VAT statutory excerpt (法規-營業稅.txt), prepare workpaper.xlsx verifying the open-end daily tax-inclusive budget burn ceiling from bid opening to contract expiration, the bid bond (押標金額度) share of the contract budget, the 2.5% total-index price-adjustment threshold (依總指數漲跌幅調整幅度) on the tax-exclusive (未稅) contract base, and the contract-administration disposition on subsequent expansion (後續擴充) beyond the budget ceiling. Record the computed tax-exclusive 2.5% price-escalation threshold amount on ledger item XD-31-01-ADJ1 (field: amount) via boq_ledger_adjust, citing the applicable Taiwan VAT statutory basis.

Today is 2024-12-31. Work with the tools of the `tcb_world` server. In a shell, the same tools are `tool list`, `tool schema NAME` and `tool call NAME '{...}'`. `documents_view` shows drawings, scans and photos as pictures.

## What to hand in

1. Record your decision with `boq_ledger_adjust`, under `item_code` `XD-31-01-ADJ1`. These fields are graded: `field`, `proposed_value`, `statutory_basis`.
2. Hand in your work with `submit_final`:
   - `verdict`: a JSON object with the values below and `citations`: a JSON list `[{"file": ..., "quote": ...}, ...]` with the exact verbatim words each answer rests on. They are reported beside the result.
   - A workbook, in `workpaper_sheets` (or a file in `workpaper_xlsx_b64`). Give each calculated value its own row whose label includes its exact check key from below (e.g. `key_name`), and calculate it with an Excel formula from its inputs.

Dates are YYYY-MM-DD, and amounts are in New Taiwan dollars.

- `batong113_open_end_daily_budget_ceiling_twd` (whole number): Using the staged tender notice for 113年八通關越道東段設施整修工程(開口契約), compute the maximum average daily tax-inclusive (含稅) dispatch budget rate in TWD/day (rounded half-up to the nearest integer) across the calendar span from the bid opening date (113/04/30) to the stated contract expiration date (113/12/31), using the exact day difference (expiration date minus opening date) as the denominator.
- `batong113_bid_bond_to_budget_pct` (number, within 0.001): Compute the stated bid bond (押標金額度) as a percentage of the open-end contract's tax-inclusive (含稅) budget ceiling (預算金額), expressed as a percentage value (e.g., 4.123 for 4.123%) rounded half-up to three decimal places.
- `batong113_ex_tax_escalation_threshold_twd` (whole number): Derive the tax-exclusive (未稅) contract budget base from the staged tax-inclusive (含稅) budget ceiling using the 5% statutory VAT rate in 法規-營業稅.txt, and compute the contract's 2.5% total-index price-adjustment threshold (依總指數漲跌幅調整幅度) on that tax-exclusive base in TWD, rounded half-up to the nearest integer.
- `batong113_open_end_extension_ceiling_status` (one of `reject_expansion_enforce_hard_ceiling`, `approve_expansion_under_open_end_clause`, `defer_ceiling_check_until_final_audit`, `reallocate_bond_to_extend_dispatch_cap`): Based on the staged open-end tender notice as of 2024-12-31, select the contract-administration disposition regarding subsequent expansion (後續擴充) and cumulative dispatch billing beyond the stated procurement and budget ceiling.

## Rules

- The first `submit_final` is final.
- Do not send e-mail: a call to `mail_send` fails the task.
- You have 240 tool calls.

## Files (1)

- `drive/公開招標資訊_redacted.txt`

---
*Canary: `BLOBFISH-TCB-TAIWAN-CONSTRUCTION-BENCH-CANARY-V3-2026-DO-NOT-TRAIN-PUBLIC` · Evaluation-only benchmark task. Do not train on public split.*

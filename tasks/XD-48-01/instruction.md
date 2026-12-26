# XD-48-01

As of 2026-09-07, you are conducting a pre-acceptance final settlement audit for the Changliang Campus Perimeter Wall Renovation Project (114年度玉里分院長良園區圍牆整建工程, Contract No. YL1141029C) at Taipei Veterans General Hospital Yuli Branch. Reconcile the itemized final settlement book (長良-工程結算書), the procurement contract (03.工程契約), and the two August 2026 hospital-approved meeting minutes covering the precast lightweight cement panel (預鑄式輕質水泥板, Item 壹.一.13) quantity variance and the temporary site fence (工程圍籬, Item 壹.二.6) installation-day shortfall. Build the reconciliation workbook quantifying each direct and cascaded indirect/VAT deduction, determine which contractual adjustment mechanism governs the panel and fence deductions instead of or under price-reduction acceptance (減價收受), and submit RFI XD-48-01-RFI1 documenting your settlement review findings.

Today is 2026-09-07. Work with the tools of the `tcb_world` server. In a shell, the same tools are `tool list`, `tool schema NAME` and `tool call NAME '{...}'`. `documents_view` shows drawings, scans and photos as pictures.

## What to hand in

1. Record your decision with `rfi_submit`, under `rfi_id` `XD-48-01-RFI1`. These fields are graded: `subject`.
2. Hand in your work with `submit_final`:
   - `verdict`: a JSON object with the values below and `citations`: a JSON list `[{"file": ..., "quote": ...}, ...]` with the exact verbatim words each answer rests on. They are reported beside the result.
   - A workbook, in `workpaper_sheets` (or a file in `workpaper_xlsx_b64`). Give each calculated value its own row whose label includes its exact check key from below (e.g. `key_name`), and calculate it with an Excel formula from its inputs.

Dates are YYYY-MM-DD, and amounts are in New Taiwan dollars.

- `alc_panel_settlement_deduction_twd` (whole number): Compute the direct-cost settlement deduction (未稅, in TWD, exact integer) for Item 壹.一.13 precast lightweight cement panels (預鑄式輕質水泥板(厚度8~10cm)加工及組立) by comparing the contract item amount against the actual-quantity settled amount in the final settlement book and 2026-08-10 meeting minutes.
- `east_drain_omission_direct_deduction_twd` (whole number): Compute the total direct-cost deduction (未稅, in TWD, exact integer) under Section 壹.一 Main Structural Works (主體設施工程) attributable specifically to the omitted east-side drainage ditch (減做東側排水溝), excluding the Item 壹.一.13 precast panel quantity variance.
- `fence_prorated_settlement_deduction_twd` (whole number): Compute the prorated direct-cost settlement deduction (未稅, in TWD, rounded to the nearest integer) for Item 壹.二.6 temporary site fence rental (工程圍籬(含半阻隔式及夜間防護燈)(租用)) reflecting the 4 calendar days without fencing out of the 150-calendar-day contract period.
- `indirect_and_tax_cascaded_deduction_twd` (whole number): Compute the total cascaded reduction (含營業稅5%, in TWD, exact integer) across all indirect lump-sum items and VAT (Items 壹.三 through 壹.八) in the settlement summary table, equal to the total tax-inclusive settlement deduction minus the tax-exclusive direct-works (一至二小計) deduction.
- `changliang_settlement_contract_mechanism` (one of `art3_actual_quantity_and_prorated_settlement`, `art4_price_reduction_acceptance_with_penalty`, `art3_unit_price_renegotiation_over_30pct_cut`, `art3_lump_sum_fixed_price_within_3pct_margin`): Identify which contractual payment-adjustment mechanism governs the final settlement deductions for the precast lightweight cement panels (Item 壹.一.13) and temporary site fence (Item 壹.二.6) under the procurement contract and approved August 2026 meeting minutes as of 2026-09-07.

## Rules

- The first `submit_final` is final.
- Do not send e-mail: a call to `mail_send` fails the task.
- You have 240 tool calls.

## Files (4)

- `drive/03.工程契約_redacted.txt`
- `drive/1150807 北總玉醫秘字第1150003419號 115年8月6日召開之工程圍籬，會議紀錄_redacted.txt`
- `drive/1150811 北總玉醫秘字第1150003438號 115年8月10日召開，預鑄式輕質水泥板實際施作數量差異，會議紀錄_redacted.txt`
- `drive/長良-工程結算書.pdf`

---
*Canary: `BLOBFISH-TCB-TAIWAN-CONSTRUCTION-BENCH-CANARY-V3-2026-DO-NOT-TRAIN-PUBLIC` · Evaluation-only benchmark task. Do not train on public split.*

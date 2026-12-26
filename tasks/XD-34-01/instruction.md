# XD-34-01

As of 2026-05-22, you are the senior civil engineer reviewing reinforcing bar material test submittal XD-34-01-SUB1 for the Changliang Campus Perimeter Wall Renovation Project (114年度玉里分院長良園區圍牆整建工程, Contract No. YL1141029C) on behalf of Taipei Veterans General Hospital Yuli Branch (臺北榮民總醫院玉里分院) and supervision firm Longcheng Engineering Consultants (隆成工程顧問有限公司). The supplier Shyeh Sheng Fuat Steel & Iron Works (協勝發鋼鐵廠股份有限公司, supplied via 仟吉鐵材有限公司) was previously approved with three quality test certificates (品質證明書) and non-radiation certificates under letter 北總玉醫秘字第1150000051號, and two March 2026 TAF-accredited laboratory test reports (Nos. 2601882 and 2601941, tested to CNS 560:2018 by 佳暐實業有限公司工程材料實驗室, TAF 2641) have now been submitted with a laboratory note declining to issue a statement of conformity (不具符合性聲明). Reconcile the approved mill certificate total tonnage, verify directly the measured mechanical test results for both D16 SD280W and D10 SD280 specimens against the CNS 560:2018 specification limits in your workpaper, and record the formal submittal disposition (APPROVE, REJECT, or HOLD_FOR_RETEST) for submittal XD-34-01-SUB1 citing the governing standard.

Today is 2026-05-22. Work with the tools of the `tcb_world` server. In a shell, the same tools are `tool list`, `tool schema NAME` and `tool call NAME '{...}'`. `documents_view` shows drawings, scans and photos as pictures.

## What to hand in

1. Record your decision with `submittal_disposition_set`, under `submittal_id` `XD-34-01-SUB1`. These fields are graded: `disposition`, `statutory_basis`. Valid `disposition` values: `APPROVE`, `REJECT`, `HOLD_FOR_RETEST`.
2. Hand in your work with `submit_final`:
   - `verdict`: a JSON object with the values below and `citations`: a JSON list `[{"file": ..., "quote": ...}, ...]` with the exact verbatim words each answer rests on. They are reported beside the result.
   - A workbook, in `workpaper_sheets` (or a file in `workpaper_xlsx_b64`). Give each calculated value its own row whose label includes its exact check key from below (e.g. `key_name`), and calculate it with an Excel formula from its inputs.

Dates are YYYY-MM-DD, and amounts are in New Taiwan dollars.

- `changliang_mill_cert_total_tonnage` (number, within 0.01): Combined total reinforcing bar weight (in metric tons, TON, rounded to 2 decimal places) across all three Shyeh Sheng Fuat (協勝發鋼鐵廠) quality test certificates (品質證明書 Nos. 251114D0032, 251218D0022, and 251113D0049) approved under letter 北總玉醫秘字第1150000051號.
- `d16_sd280w_yield_upper_margin_n_mm2` (whole number): Remaining margin below the CNS 560:2018 upper yield strength limit (in N/mm², exact integer) for the tested D16 SD280W rebar specimen in TAF lab report No. 2601882, computed as the upper yield limit minus the measured yield point (降伏點規範上限減試驗值).
- `d10_sd280_tensile_excess_n_mm2` (whole number): Margin by which the measured tensile strength exceeds the CNS 560:2018 minimum requirement (in N/mm², exact integer) for the tested D10 SD280 rebar specimen in TAF lab report No. 2601941, computed as the measured tensile strength minus the minimum limit (抗拉強度試驗值減規範下限).
- `d16_sd280w_elongation_surplus_pct` (whole number): Margin by which the measured elongation exceeds the CNS 560:2018 minimum requirement (in percentage points, exact integer) for the tested D16 SD280W rebar specimen in TAF lab report No. 2601882, computed as measured elongation minus minimum specification elongation (伸長率試驗值減規範下限).
- `changliang_rebar_test_submittal_disposition` (one of `APPROVE`, `REJECT`, `HOLD_FOR_RETEST`): Formal engineering disposition for rebar test report submittal XD-34-01-SUB1 (Reports No. 2601882 and No. 2601941) after verifying all measured physical, mechanical, and bend test parameters against CNS 560:2018 and accounting for the TAF laboratory's non-conformity-statement footnote.

## Rules

- The first `submit_final` is final.
- Do not send e-mail: a call to `mail_send` fails the task.
- You have 240 tool calls.

## Files (3)

- `drive/1150113 北總玉醫秘字第1150000051號 114年度玉里分院長良園區圍牆整建工程 鋼筋材料核定_redacted.txt`
- `drive/1150303-長良-佳暐-鋼筋試驗_redacted.txt`
- `drive/1150305-長良-佳暐-鋼筋試驗_redacted.txt`

---
*Canary: `BLOBFISH-TCB-TAIWAN-CONSTRUCTION-BENCH-CANARY-V3-2026-DO-NOT-TRAIN-PUBLIC` · Evaluation-only benchmark task. Do not train on public split.*

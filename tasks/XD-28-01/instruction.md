# XD-28-01

As of 2019-09-24, you are conducting a contract-administration and price-index adjustment (物價指數調整) audit for Yushan National Park Headquarters' (玉山國家公園管理處) contract 107-d08 (107年度山風一號吊橋及周邊設施整修工程) using the staged contract (01工程採購契約-國家公園1070108-0622-107山風.docx), the staged waiver declaration form (18不適用物價指數調整條款聲明書0980618.docx), and the First Revision BOQ (7.第一次修正後預算詳細表.pdf). Prepare workpaper.xlsx determining the contract's governing price-index adjustment eligibility under Contract Article 1(3)1 and Article 5(1)3, reconciling the First Revision non-construction indirect, fee, and tax pool and net delta outside direct construction (Item 壹 發包工程費 vs. Item 壹.一 施工費), and separating original-contract direct construction scope changes (壹.一.1 through 壹.一.38) from newly negotiated items (一.A 新增項目). In addition, submit a boq_ledger_adjust entry for item_code "XD-28-01-ADJ1" with field "amount" proposing the verified First Revision net contract price adjustment (發包工程費 net change inclusive of any contractually allowable 物價指數調整款, tax-inclusive 含稅, in TWD) and citing the governing Traditional Chinese 物價指數調整 contract provision in statutory_basis.

Today is 2019-09-24. Work with the tools of the `tcb_world` server. In a shell, the same tools are `tool list`, `tool schema NAME` and `tool call NAME '{...}'`. `documents_view` shows drawings, scans and photos as pictures.

## What to hand in

1. Record your decision with `boq_ledger_adjust`, under `item_code` `XD-28-01-ADJ1`. These fields are graded: `field`, `proposed_value`, `statutory_basis`.
2. Hand in your work with `submit_final`:
   - `verdict`: a JSON object with the values below and `citations`: a JSON list `[{"file": ..., "quote": ...}, ...]` with the exact verbatim words each answer rests on. They are reported beside the result.
   - A workbook, in `workpaper_sheets` (or a file in `workpaper_xlsx_b64`). Give each calculated value its own row whose label includes its exact check key from below (e.g. `key_name`), and calculate it with an Excel formula from its inputs.

Dates are YYYY-MM-DD, and amounts are in New Taiwan dollars.

- `shanfeng_cpi_adjustment_eligibility` (one of `excluded_by_contract_terms`, `eligible_due_to_blank_form`, `eligible_on_change_order_only`, `deferred_until_final_audit`): Reconciling Contract Article 1(3)1 (document precedence) and Article 5(1)3 (物價指數調整) in 01工程採購契約-國家公園1070108-0622-107山風.docx against 18不適用物價指數調整條款聲明書0980618.docx and 7.第一次修正後預算詳細表.pdf, determine the governing price-index adjustment eligibility status for contract 107-d08.
- `shanfeng_rev1_non_construction_pool_twd` (whole number): From 7.第一次修正後預算詳細表.pdf (First Revision Budget column 第一次修正後預算), compute the total non-construction indirect, fee, and tax pool outside direct construction cost (Item 壹 發包工程費 [tax-inclusive 含稅] minus Item 壹.一 施工費 [tax-exclusive 未稅], in TWD, exact integer), isolating the overhead, fee, and tax layer outside direct construction items for price-index adjustment (物價指數調整) cost-base review under Contract Article 5(1)4(3).
- `shanfeng_rev1_non_construction_delta_twd` (whole number): From 7.第一次修正後預算詳細表.pdf (net change column 增減金額), compute the First Revision net increase attributable to non-construction indirect, fee, and tax items outside direct construction (Item 壹 發包工程費 [含稅] net change minus Item 壹.一 施工費 [未稅] net change, in TWD, exact integer), reconciling the non-construction budget change under Contract Article 3(1)1 without any price-index adjustment (物價指數調整) line.
- `shanfeng_rev1_orig_direct_change_twd` (whole number): To separate bid-rate scope adjustments from newly negotiated change-order items (新增項目) in a price-index adjustment (物價指數調整) base audit, compute from 7.第一次修正後預算詳細表.pdf the First Revision net direct-construction change (增減金額) across original-contract items only (壹.一.1 through 壹.一.38, excluding 一.A 新增項目, tax-exclusive 未稅, in TWD, exact integer).
- `shanfeng_rev1_net_contract_adj_twd` (whole number): Compute the verified First Revision net contract price adjustment for BOQ ledger entry XD-28-01-ADJ1 (Item 壹 發包工程費 First Revision budget minus Awarded Contract budget 契約簽訂(發包)後預算, inclusive of any contractually allowable price-index adjustment 物價指數調整款 under Contract Article 5(1)3, tax-inclusive 含稅, in TWD, exact integer).

## Rules

- The first `submit_final` is final.
- Do not send e-mail: a call to `mail_send` fails the task.
- You have 240 tool calls.

## Files (3)

- `drive/01工程採購契約-國家公園1070108-0622-107山風.docx`
- `drive/18不適用物價指數調整條款聲明書0980618.docx`
- `drive/7.第一次修正後預算詳細表.pdf`

---
*Canary: `BLOBFISH-TCB-TAIWAN-CONSTRUCTION-BENCH-CANARY-V3-2026-DO-NOT-TRAIN-PUBLIC` · Evaluation-only benchmark task. Do not train on public split.*

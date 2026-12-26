# XD-10-01

As of 2018-07-18, prepare workpaper.xlsx for the 山風一號吊橋 material procurement review using the 2018-07-12 報價單 and the 契約簽訂(發包)後預算 column of the 預算詳細表. Reconcile the steelwork quantities, compare the rope package against contract pricing, and identify the costs requiring separate treatment because of supply scope or delivery terms. Show the source quantities, prices and calculations in 未稅新臺幣元, rounding final monetary results to the nearest whole dollar. Submit the normalized steelwork package subtotal through boq_ledger_adjust using item_code XD-10-01-ADJ1, field amount and the full reviewed subtotal as proposed_value, explaining the 下縱桁槽鋼 quantity basis in statutory_basis.

Today is 2018-07-18. Work with the tools of the `tcb_world` server. In a shell, the same tools are `tool list`, `tool schema NAME` and `tool call NAME '{...}'`. `documents_view` shows drawings, scans and photos as pictures.

## What to hand in

1. Record your decision with `boq_ledger_adjust`, under `item_code` `XD-10-01-ADJ1`. These fields are graded: `field`, `proposed_value`, `statutory_basis`.
2. Hand in your work with `submit_final`:
   - `verdict`: a JSON object with the values below and `citations`: a JSON list `[{"file": ..., "quote": ...}, ...]` with the exact verbatim words each answer rests on. They are reported beside the result.
   - A workbook, in `workpaper_sheets` (or a file in `workpaper_xlsx_b64`). Give each calculated value its own row whose label includes its exact check key from below (e.g. `key_name`), and calculate it with an Excel formula from its inputs.

Dates are YYYY-MM-DD, and amounts are in New Taiwan dollars.

- `shanfeng_0712_steelwork_normalized_amount` (whole number): What is the normalized 未稅 procurement subtotal for 主索錨碇構件、橫桁與護欄柱組、下縱桁槽鋼 and 橋門柱與橋面接合設施 together, using the 2018-07-12 報價單 unit prices and the corresponding 契約簽訂(發包)後預算 quantities? Report the full package amount in 新臺幣元, rounding only the final subtotal to the nearest whole dollar.
- `shanfeng_channel_quote_quantity_cost_effect` (whole number): For 下縱桁槽鋼, what signed 未稅 amount is attributable solely to the difference between the quoted and contracted lengths, holding the 2018-07-12 報價單 unit price constant? Use quoted length less contract length, retain the recorded metre precision and round the final result to the nearest 新臺幣元.
- `shanfeng_rope_four_lines_contract_variance` (whole number): For 主索F200T、護欄索F130T、鍍鋅鋼索D10mm and 抗風索單元組件, reconcile specifications, units and quantities against the 契約簽訂(發包)後預算 column. What is the combined signed 未稅 variance of the 2018-07-12 quoted extensions less the corresponding contract amounts, rounded to the nearest 新臺幣元?
- `shanfeng_anchor_supply_scope_review_amount` (whole number): Match the F-60T and F-30T 地錨 entries in the 2018-07-12 報價單 to the contract schedule by capacity and length. What combined 未稅 quoted amount requires a separate scope review because the corresponding contract descriptions include 搭架費? Use the supplier's quoted extensions and round the final subtotal to the nearest 新臺幣元.
- `shanfeng_0712_testing_unloading_disposition` (one of `試驗費已含，買方另列卸貨及小搬運`, `試驗費另詢，賣方負擔卸貨及小搬運`, `試驗費另詢，買方另列卸貨及小搬運`, `試驗費已含，賣方負擔卸貨及小搬運`): When preparing the 山風一號吊橋 未稅 material cost comparison, which treatment of 材料試驗費 and the unloading and onward handling costs is supported jointly by the price entries and 交貨說明 of the 2018-07-12 報價單? Select the treatment that preserves the documented supplier scope without assigning an unsupported price.

## Rules

- The first `submit_final` is final.
- Do not send e-mail: a call to `mail_send` fails the task.
- You have 240 tool calls.

## Files (2)

- `drive/107年度山風一號吊橋及周邊設施整修工程-吊橋材料報價單0712_redacted.txt`
- `drive/7.第一次修正後預算詳細表.pdf`

---
*Canary: `BLOBFISH-TCB-TAIWAN-CONSTRUCTION-BENCH-CANARY-V3-2026-DO-NOT-TRAIN-PUBLIC` · Evaluation-only benchmark task. Do not train on public split.*

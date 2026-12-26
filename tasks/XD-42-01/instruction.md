# XD-42-01

As of 2019-02-21, you are reviewing the First Contract Change Order (第一次契約變更設計) package submitted under submittal ID XD-42-01-SUB1 for the Yushan National Park Headquarters (玉山國家公園管理處) Shanfeng No. 1 Suspension Bridge and Surrounding Facilities Refurbishment Project (107年度山風一號吊橋及周邊設施整修工程). Using the contract drawings (工程設計圖說), the CO1 itemized change summary (變更設計概要表), the CO1 cost comparison table (第一次契約變更設計統計表), and the Soil and Water Conservation Bond Regulations (水土保持保證金繳納及保管運用辦法), reconcile the simplified SWCB on-site review additions (簡易水土保持申報案現勘審查會議紀錄意見) against the design-unit items and contract-level totals, verify the statutory SWCB bond obligation for the project owner, and issue your engineering review letter (action-memo.docx) and submittal disposition for XD-42-01-SUB1 citing the applicable statutory basis.

Today is 2019-02-21. Work with the tools of the `tcb_world` server. In a shell, the same tools are `tool list`, `tool schema NAME` and `tool call NAME '{...}'`. `documents_view` shows drawings, scans and photos as pictures.

## What to hand in

1. Record your decision with `submittal_disposition_set`, under `submittal_id` `XD-42-01-SUB1`. These fields are graded: `disposition`, `statutory_basis`. Valid `disposition` values: `APPROVE`, `REJECT`, `HOLD_FOR_RETEST`.
2. Hand in your work with `submit_final`:
   - `verdict`: a JSON object with the values below and `citations`: a JSON list `[{"file": ..., "quote": ...}, ...]` with the exact verbatim words each answer rests on. They are reported beside the result.
   - A letter, in `deliverable_markdown`. State the decision on a line that begins with `決定：` or `Decision:` (including the exact decision option code from below), and include a summary table or list giving each check key name from below alongside its verified value.

Dates are YYYY-MM-DD, and amounts are in New Taiwan dollars.

- `shanfeng_co1_swcb_opinion16_access_road_subtotal_twd` (whole number): Compute the combined direct cost addition (in whole TWD, pre-indirect/pre-tax 預估增減金額 as itemized in 5.概要表) of all CO1 items mandated specifically by Opinion (16) (意見(16)) of the 2018-08-27 simplified SWCB on-site review meeting for the east-bank temporary access road and slope-protection works.
- `shanfeng_co1_design_unit_absolute_change_twd` (whole number): Compute the combined absolute dollar magnitude (增加金額與減少金額絕對值合計, in whole TWD, as itemized in 5.概要表) of all CO1 items attributed to the design unit (責任歸屬：設計單位) for evaluating the 5% design-error threshold referenced in Note 4.
- `shanfeng_co1_summary_vs_itemized_net_gap_twd` (whole number): Compute the exact dollar difference (in whole TWD) between the CO1 net construction contract change for 壹.發包工作費 (第一次變更金額 增減帳合計, tax-inclusive contract total in 4.統計表) and the combined net total of the 10 itemized CO1 entries (SWCB review items plus design-unit items in 5.概要表).
- `shanfeng_owner_swcb_payable_bond_twd` (whole number): Determine the actual statutory Soil and Water Conservation performance bond (水土保持保證金, in whole TWD) payable by the project owner (玉山國家公園管理處) under Articles 2 and 5 of the Soil and Water Conservation Bond Regulations (水土保持保證金繳納及保管運用辦法).
- `shanfeng_co1_swcb_package_disposition` (one of `approve_co1_with_design_split`, `hold_co1_for_swcb_bond_filing`, `reject_co1_for_cap_exceedance`): Select the warranted engineering review disposition for CO1 submittal XD-42-01-SUB1 based on the SWCB on-site review attribution, design-unit responsibility split, contract-change threshold ratios, and statutory SWCB bond applicability.

## Rules

- The first `submit_final` is final.
- Do not send e-mail: a call to `mail_send` fails the task.
- You have 240 tool calls.

## Files (4)

- `drive/4.統計表_redacted.txt`
- `drive/44工程設計圖說_redacted.txt`
- `drive/5.概要表_redacted.txt`
- `drive/法規/法規-水土保持保證金.txt`

---
*Canary: `BLOBFISH-TCB-TAIWAN-CONSTRUCTION-BENCH-CANARY-V3-2026-DO-NOT-TRAIN-PUBLIC` · Evaluation-only benchmark task. Do not train on public split.*

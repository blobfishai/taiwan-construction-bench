# XD-46-01

As of 2023-08-31, review the three August 2023 Change Order No. 1 (`第1次變更設計`) budget drafts for Yushan National Park Headquarters contract `112 - d10` (`112年八通關越道東段設施整修工程`) addressing force-majeure typhoon damage from Typhoons Doksuri (`杜蘇芮`) and Khanun (`卡努`). Reconcile the typhoon-damage repair (`颱風災損整修`) cost revisions across the 2023-08-21, 2023-08-23, and 2023-08-31 packages, verify the net contract budget impact and the ratio of cumulative new storm-repair items to the original contract amount, and determine the appropriate review disposition for the agency action memo (`action-memo.docx`). Submit RFI `XD-46-01-RFI1` flagging the `颱風災損` line-item cost movements and requesting substantiation and construction all-risk insurance (`營造綜合保險`) coverage clarification prior to final settlement.

Today is 2023-08-31. Work with the tools of the `tcb_world` server. In a shell, the same tools are `tool list`, `tool schema NAME` and `tool call NAME '{...}'`. `documents_view` shows drawings, scans and photos as pictures.

## What to hand in

1. Record your decision with `rfi_submit`, under `rfi_id` `XD-46-01-RFI1`. These fields are graded: `subject`.
2. Hand in your work with `submit_final`:
   - `verdict`: a JSON object with the values below and `citations`: a JSON list `[{"file": ..., "quote": ...}, ...]` with the exact verbatim words each answer rests on. They are reported beside the result.
   - A letter, in `deliverable_markdown`. State the decision on a line that begins with `決定：` or `Decision:` (including the exact decision option code from below), and include a summary table or list giving each check key name from below alongside its verified value.

Dates are YYYY-MM-DD, and amounts are in New Taiwan dollars.

- `storm_direct_cost_revision_delta_twd` (whole number): Compute the net change in tax-exclusive (`未稅`) direct typhoon-damage repair costs (in exact integer TWD) from the 2023-08-21 initial budget detail (`颱風災損整修小計`) to the 2023-08-31 revised Change Order No. 1 statistics table (`累計新增項目金額`, items 8.1 through 8.6), calculated as the 2023-08-31 figure minus the 2023-08-21 figure.
- `trail_collapse_and_fallen_tree_increase_twd` (whole number): Compute the combined tax-exclusive (`未稅`) direct-cost increase (in exact integer TWD) between the 2023-08-23 Change Order No. 1 summary and the 2023-08-31 revised summary across the two trail-clearance storm-damage items `壹.八.8.5 倒木清理` and `壹.八.8.6 路徑崩塌簡易清理` combined.
- `revised_co1_net_contract_addition_twd` (whole number): Compute the tax-inclusive (`含稅`) net contract budget addition (`本次變更總預算金額合計`, in exact integer TWD) under the 2023-08-31 revised Change Order No. 1 package after offsetting the cancelled skylight canopy item (`壹.二.2.4 2F新設透光遮雨板`) against the gross addition (storm-repair direct items plus proportional indirect fees and 5% business tax `營業稅`).
- `storm_new_items_share_of_original_contract_pct` (number, within 0.01): Compute the ratio of the 2023-08-31 cumulative new typhoon-damage repair items (`累計新增項目金額`, tax-exclusive `未稅`) to the original contract total (`原總預算金額`, tax-inclusive `含稅`) as reported in the 2023-08-31 Change Order No. 1 statistics table (`變更統計表`), expressed as a percentage value rounded to two decimal places (for example, `15.25` for `15.25%`).
- `co1_storm_claim_review_disposition` (one of `approve_final_without_negotiation`, `advance_with_rfi_and_negotiation`, `reject_for_exceeding_fifty_pct_cap`): Determine the engineering review disposition as of 2023-08-31 for the revised Change Order No. 1 typhoon-damage package, considering the 50% new-item threshold check, the undated/unapproved status of the 2023-08-31 summary, the material August unit-cost revisions, and the absence of construction all-risk insurance (`營造綜合保險`) claim reconciliation.

## Rules

- The first `submit_final` is final.
- Do not send e-mail: a call to `mail_send` fails the task.
- You have 240 tool calls.

## Files (3)

- `drive/112八通關-第一次變更(1120831修正(用印-P16-P17_redacted.txt`
- `drive/112八通關-第一次變更契約預算書1120823(用印-P16-P24_redacted.txt`
- `drive/112八通關-變更設計預算書1120821-變更明細_redacted.txt`

---
*Canary: `BLOBFISH-TCB-TAIWAN-CONSTRUCTION-BENCH-CANARY-V3-2026-DO-NOT-TRAIN-PUBLIC` · Evaluation-only benchmark task. Do not train on public split.*

# XD-46-01 專案工程審查意見書 (Engineering Review Letter)

- 專案標案審查日期：2023-08-31
- 審查類別：46-typhoon-damage-photo-and-insurance-claim

決定：附條件續辦議價及補正佐證

經核對「112年八通關越道東段設施整修工程」（案號112-d10）112年8月21日、8月23日及8月31日三版第1次變更設計資料，杜蘇芮及卡努颱風災損直接工程費由8月21日之830,095元調整至8月31日之963,354元（未稅），淨增加133,259元。其中8月23日至8月31日間，「壹.八.8.5倒木清理」由54,020元增至94,080元、「壹.八.8.6路徑崩塌簡易清理」由209,840元增至266,520元，兩項合計調增96,740元（未稅）。8月31日修正版計入間接費用及營業稅增加90,432元並扣除取消之「2F新設透光遮雨板」362,700元後，契約淨增691,086元（含稅，總額由7,880,000元增至8,571,086元），累計新增項目占原契約比率12.23%符合未達50%之規定。鑒於8月31日表單尚未填列奉准文號與簽署日期，且原預算詳細表之「營造綜合保險」仍維持12,830元未附災損理賠或出險說明，應透過RFI（XD-46-01-RFI1）要求補正現場受損佐證、數量單價差異說明及保險理賠適用情形後，再續辦新增項目議價作業。

## 審查核算明細

| 項目 | 查核鍵值 | 核定結果 | 說明 |
| --- | --- | --- | --- |
| 颱風災損直接工程費修正增減額（未稅，元） | storm_direct_cost_revision_delta_twd | 133259 | Compute the net change in tax-exclusive (`未稅`) direct typhoon-damage repair costs (in exact integer TWD) from the 2023-08-21 initial budget detail (`颱風災損整修小計`) to the 2023-08-31 revised Change Order No. 1 statistics table (`累計新增項目金額`, items 8.1 through 8.6), calculated as the 2023-08-31 figure minus the 2023-08-21 figure. |
| 倒木清理與路徑崩塌清理合計調增金額（未稅，元） | trail_collapse_and_fallen_tree_increase_twd | 96740 | Compute the combined tax-exclusive (`未稅`) direct-cost increase (in exact integer TWD) between the 2023-08-23 Change Order No. 1 summary and the 2023-08-31 revised summary across the two trail-clearance storm-damage items `壹.八.8.5 倒木清理` and `壹.八.8.6 路徑崩塌簡易清理` combined. |
| 第1次變更修正後契約淨增金額（含稅，元） | revised_co1_net_contract_addition_twd | 691086 | Compute the tax-inclusive (`含稅`) net contract budget addition (`本次變更總預算金額合計`, in exact integer TWD) under the 2023-08-31 revised Change Order No. 1 package after offsetting the cancelled skylight canopy item (`壹.二.2.4 2F新設透光遮雨板`) against the gross addition (storm-repair direct items plus proportional indirect fees and 5% business tax `營業稅`). |
| 累計新增項目金額占原契約金額比率（%） | storm_new_items_share_of_original_contract_pct | 12.23 | Compute the ratio of the 2023-08-31 cumulative new typhoon-damage repair items (`累計新增項目金額`, tax-exclusive `未稅`) to the original contract total (`原總預算金額`, tax-inclusive `含稅`) as reported in the 2023-08-31 Change Order No. 1 statistics table (`變更統計表`), expressed as a percentage value rounded to two decimal places (for example, `15.25` for `15.25%`). |
| 第1次變更颱風災損審查決定 | co1_storm_claim_review_disposition | advance_with_rfi_and_negotiation | Determine the engineering review disposition as of 2023-08-31 for the revised Change Order No. 1 typhoon-damage package, considering the 50% new-item threshold check, the undated/unapproved status of the 2023-08-31 summary, the material August unit-cost revisions, and the absence of construction all-risk insurance (`營造綜合保險`) claim reconciliation. |

## 關鍵數值與日期彙整

- 颱風災損直接工程費修正增減額（未稅，元）（storm_direct_cost_revision_delta_twd）：133259
- 倒木清理與路徑崩塌清理合計調增金額（未稅，元）（trail_collapse_and_fallen_tree_increase_twd）：96740
- 第1次變更修正後契約淨增金額（含稅，元）（revised_co1_net_contract_addition_twd）：691086
- 累計新增項目金額占原契約金額比率（%）（storm_new_items_share_of_original_contract_pct）：12.23
- 第1次變更颱風災損審查決定（co1_storm_claim_review_disposition）：附條件續辦議價及補正佐證

## 原始卷證引據

- [drive/112八通關-變更設計預算書1120821-變更明細_redacted.txt]：第1次變更設計修正預算詳細表
- [drive/112八通關-變更設計預算書1120821-變更明細_redacted.txt]：營造綜合保險（含第三人意外責任險、雇主意外責任
- [drive/112八通關-第一次變更契約預算書1120823(用印-P16-P24_redacted.txt]：因受「杜蘇芮」及「卡努」颱風影響，山區持續降雨，
- [drive/112八通關-第一次變更契約預算書1120823(用印-P16-P24_redacted.txt]：土石鬆軟，造成路徑多處崩塌，嚴重影響通行安全，故
- [drive/112八通關-第一次變更(1120831修正(用印-P16-P17_redacted.txt]：28日營玉環字第1121007995號函內容辦理。
- [drive/112八通關-第一次變更(1120831修正(用印-P16-P17_redacted.txt]：累計新增項目金額/原契約金額%＜50%

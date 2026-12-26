# XD-47-01 專案工程審查意見書 (Engineering Review Letter)

- 專案標案審查日期：2026-07-30
- 審查類別：47-completion-report-and-preliminary-inspection

決定：未檢附資料不予受理並自115年7月20日起算遲延違約計罰

經核對「114年度玉里分院長良園區圍牆整建工程」（契約編號：YL1141029C）工程竣工報告表（北總玉醫秘字第1150100479號），本案開工日期為114年12月19日、訂約工期150日曆天（訂約竣工日期115年5月17日），廠商於115年7月4日申報並經確認實際竣工，實際施工總工期為198日曆天。本院前依政府採購法施行細則第92條第1項於115年7月8日會同監造單位辦理現場竣工確認（北總玉醫秘字第1150003162號），確認各項數量符合契約及圖說規定（其中東側、北側02及西側3處10cm厚140kg/cm2 PC破損面修補實測寬度分別為110cm、107cm及104cm，合計超出圖說規定100cm共21cm），並請廠商於正式驗收前補強粉光不平整等事項。依工程契約第15條第2款規定，廠商應於竣工次日起15日內即115年7月19日（2026-07-19）前提送竣工圖表等相關資料報請監造單位審查；惟查東岳營造有限公司115年7月24日來函僅敘明提送而實際並未檢附（北總玉醫秘字第1150003338號），已逾契約期限。據此，本案維持原竣工確認結果，不予受理該份未檢附資料之函報，並依契約第17條自115年7月20日起算遲延違約計罰，截至115年7月30日止已累計11日曆天，相關違約金將於工程結算款中扣抵。

## 審查核算明細

| 項目 | 查核鍵值 | 核定結果 | 說明 |
| --- | --- | --- | --- |
| 實際施工總工期(日曆天) | changliang_actual_construction_duration_days | 198 | Compute the contractor's actual total construction duration in calendar days for the Changliang Campus Perimeter Wall Renovation Project (114年度玉里分院長良園區圍牆整建工程), counted inclusively from the recorded commencement date (開工日期) through the actual completion date (實際竣工日期) on the Completion Report Form (工程竣工報告表). Report as an exact integer. |
| 竣工圖表提送契約期限 | changliang_asbuilt_submission_deadline | 2026-07-19 | Determine the contractual deadline date (ISO format YYYY-MM-DD) by which 東岳營造有限公司 was required to submit the as-built drawings and completion settlement documents (工程竣工圖表等相關資料) to the supervision unit under Contract Article 15(2) (工程契約第15條第2款), counted as 15 calendar days starting the day after the verified completion date. |
| PC破損面修補實測超出圖說總寬度(cm) | changliang_pc_repair_total_excess_width_cm | 21 | From the 115年7月8日 Completion Confirmation Record (竣工確認紀錄), sum the excess width in centimeters (actual measured width minus drawing-specified width) across all inspected 10cm-thick 140kg/cm2 PC damaged-surface repair locations (破損面修補 10cm 厚 140kg/cm2PC). Report as an exact integer in cm. |
| 截至115年7月30日竣工資料遲延計罰日數(日曆天) | changliang_asbuilt_late_penalty_accrued_days | 11 | As of 2026-07-30 (115年7月30日), compute the number of calendar days of late-submission liquidated damages (遲延違約計罰) accrued for the unsubmitted as-built drawings and settlement documents, counted inclusively from the penalty accrual start date stated in Letter 北總玉醫秘字第1150003338號 through 2026-07-30. Report as an exact integer. |
| 竣工資料審查處置決定 | changliang_asbuilt_package_review_disposition | reject_and_assess_late_penalty | Select the contractually proper administrative disposition as of 2026-07-30 regarding 東岳營造有限公司's 115年7月24日 letter purporting to submit the completion settlement documents without enclosing them, given the prior 115年7月8日 completion confirmation and Contract Articles 15(2) and 17. |

## 關鍵數值與日期彙整

- 實際施工總工期(日曆天)（changliang_actual_construction_duration_days）：198
- 竣工圖表提送契約期限（changliang_asbuilt_submission_deadline）：2026-07-19
- PC破損面修補實測超出圖說總寬度(cm)（changliang_pc_repair_total_excess_width_cm）：21
- 截至115年7月30日竣工資料遲延計罰日數(日曆天)（changliang_asbuilt_late_penalty_accrued_days）：11
- 竣工資料審查處置決定（changliang_asbuilt_package_review_disposition）：未檢附資料不予受理並自115年7月20日起算遲延違約計罰

## 原始卷證引據

- [inbox/1150715北總玉醫秘字第1150100479號 工程竣工報告表_redacted.txt]：旨案於115年7月4日申報竣工，本院依政府採購法施行細
- [drive/1150714 北總玉醫秘字第1150003162號 於7月4日申報竣工案，業於115年7月8日辦理竣工查驗確認之驗收先_redacted.txt]：本案竣工查驗合格後已核定竣工報告表，惟現場部分柱
- [drive/1150714 北總玉醫秘字第1150003162號 於7月4日申報竣工案，業於115年7月8日辦理竣工查驗確認之驗收先_redacted.txt]：3.0k+78破損面修補10cm 厚140kg/cm2PC，實際測量寬107cm 符合圖說規定寬 100cm。
- [drive/1150730 北總玉醫秘字第1150003338號 提送竣工結算相關資料一案，復如說明_redacted.txt]：依據本案工程契約第15條第2款規定，廠商應於竣工次日
- [drive/1150730 北總玉醫秘字第1150003338號 提送竣工結算相關資料一案，復如說明_redacted.txt]：經查貴公司前揭7月24日來函雖敘明提送竣工資料，惟實
- [drive/1150730 北總玉醫秘字第1150003338號 提送竣工結算相關資料一案，復如說明_redacted.txt]：本院將依契約第17條相關規定，自115年7月20日起算辦

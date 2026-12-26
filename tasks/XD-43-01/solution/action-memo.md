# XD-43-01 專案工程審查意見書 (Engineering Review Letter)

- 專案標案審查日期：2026-05-12
- 審查類別：43-site-superintendent-and-prestart-filings

決定：退回修正

經查東岳營造有限公司於114年12月18日提報本院長良園區圍牆整建工程施工及品質計畫，截至115年5月12日（歷經145日曆天），其所列品管人員仍同時登載於瑞穗鄉瑞美運動公園環境改善計畫（契約金額16,780,000元）、光復鄉馬太鞍部落故事牆工程（契約金額6,780,000元）及卓溪鄉崙山部落文化廊道工程（契約金額3,780,000元），三案契約金額合計達新臺幣27,340,000元。依本案補充施工說明書第拾條明定品管人員1名不得兼任，且施工廠商品質管制補充規定註2亦明載品管人員不得跨越其他標案，該品管人員跨案登載顯已違反契約規定；相較之下，承商專任工程人員係依營造業法受聘於公司綜理所承攬工程之技術指導，未違反不得兼任工地職務之限制，另瑞美案契約金額未達營造業法施行細則第18條新臺幣5,000萬元門檻，依法尚無應置工地主任之強制義務。綜上，本案送審文件（XD-43-01-SUB1）應予退回修正，請廠商另行指派符合資格且未跨越其他標案之品管人員，並依程序重新提報監造單位審查後轉陳本院核定。

## 審查核算明細

| 項目 | 查核鍵值 | 核定結果 | 說明 |
| --- | --- | --- | --- |
| 同時期其他三案契約金額合計(含稅新台幣元) | changliang_concurrent_other_contracts_total_twd | 27340000 | Compute the combined tax-inclusive contract sum (契約金額, 含稅, in TWD, exact integer) of the three other Hualien public-works projects (瑞穗鄉瑞美運動公園環境改善計畫, 花蓮縣光復鄉馬太鞍部落故事牆工程, and 卓溪鄉崙山村崙山部落文化廊道工程) on which the same quality officer (品管人員) is concurrently listed in East-Yue Construction's staged plans. |
| 瑞美運動公園案依法是否須設置工地主任 | ruimei_concurrent_contract_superintendent_required | 否 | Under Construction Industry Act Art. 30 and Enforcement Rules Art. 18 (營造業法第30條及施行細則第18條), verify directly whether the largest of the three concurrent overlapping contracts (瑞穗鄉瑞美運動公園環境改善計畫, park and outdoor walkway/court improvement works) triggers the mandatory statutory requirement to assign a dedicated site superintendent (工地主任). |
| 長良案計畫提報日至查核基準日歷經日曆天數 | changliang_plan_submission_to_audit_elapsed_days | 145 | Calculate the elapsed calendar days from the first submission date of the Changliang Construction and Quality Plan (施工及品質計畫提報日期) to the 2026-05-12 audit date (also the submission date of the Lunshan catch-up plan still naming the same quality officer), using exact date subtraction (end_date - start_date, integer calendar days). |
| 專任工程人員與品管人員跨標案合規查核結論 | changliang_pe_and_qc_concurrency_audit_finding | pe_permitted_across_jobs_but_qc_barred_across_jobs | Reconciling Changliang's Supplementary Construction Specification (補充施工說明書 Section 拾) and Quality Control Supplement (施工廠商品質管制補充規定) against the staged plans for Ruimei, Mataian, and Lunshan, select the accurate compliance finding regarding the contractor's named professional engineer (專任工程人員) and quality officer (品管人員) appearing across multiple firm contracts. |
| 長良案開工前計畫與人員申報審查決定 | changliang_prestart_plan_submittal_disposition | reject_and_replace_qc_staff | Determine the required agency review disposition for submittal XD-43-01-SUB1 (Changliang Construction and Quality Plan and pre-start personnel filing) as of 2026-05-12. |

## 關鍵數值與日期彙整

- 同時期其他三案契約金額合計(含稅新台幣元)（changliang_concurrent_other_contracts_total_twd）：27340000
- 長良案計畫提報日至查核基準日歷經日曆天數（changliang_plan_submission_to_audit_elapsed_days）：145
- 專任工程人員與品管人員跨標案合規查核結論（changliang_pe_and_qc_concurrency_audit_finding）：pe_permitted_across_jobs_but_qc_barred_across_jobs
- 長良案開工前計畫與人員申報審查決定（changliang_prestart_plan_submittal_disposition）：退回修正

## 原始卷證引據

- [drive/19.施工規範(merger)_redacted.txt]：(四)品管人員:1 名,不得兼任,取得行政院公共工程委員會「公共工程品質管理訓練
- [drive/19.施工規範(merger)_redacted.txt]：另代表廠商(即營造廠商)之「專任工程人員」(即技師),不得擔任上述任何一項職
- [drive/22.施工廠商品質管制補充規定.docx]：註2:依照「公共工程施工品質管理作業要點」第四點第一項第二款規定,品管人員得同時擔任其他法規允許之職務(不包括乙方之公司監察人),但不得跨越其他標案,且契約施工期間應在工地執行職務。
- [inbox/施工及品質計畫1218_redacted.txt]：提報次數:第 1 次    提報日期:114 年 12 月 18 日
- [drive/施工計畫_瑞穗鄉瑞美運動公園環境改善計畫1224_redacted.txt]：公司負責人林志明專任工程人員陳建宏工地負責人林志明品管人員張淑芬職安衛人員林志明
- [drive/115-崙山-趕工計畫.docx]：東岳營造有限公司 | 提報次數:第1次 | 提報日期:115年5月12日

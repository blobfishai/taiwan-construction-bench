# XD-02-01

As of 2019-01-28, prepare an internal engineering review letter (action-memo.docx) on 東岳營造有限公司’s potential participation in 107年度山風一號吊橋及周邊設施整修工程. Reconcile the supplier quotations with the 投標須知 provisions governing 營造業資格, substitution of qualifications and 承攬造價限額, and audit the original monetary bases in the 第一次契約變更修正預算彙整總表. Determine what the available records establish about the reason for the contractor’s procurement outcome and state your disposition on the 決定： line. Submit RFI XD-02-01-RFI1 with 承攬造價限額 in the subject, requesting the contemporaneous bidder qualification and award review records needed to substantiate the finding.

Today is 2019-01-28. Work with the tools of the `tcb_world` server. In a shell, the same tools are `tool list`, `tool schema NAME` and `tool call NAME '{...}'`. `documents_view` shows drawings, scans and photos as pictures.

## What to hand in

1. Record your decision with `rfi_submit`, under `rfi_id` `XD-02-01-RFI1`. These fields are graded: `subject`.
2. Hand in your work with `submit_final`:
   - `verdict`: a JSON object with the values below and `citations`: a JSON list `[{"file": ..., "quote": ...}, ...]` with the exact verbatim words each answer rests on. They are reported beside the result.
   - A letter, in `deliverable_markdown`. State the decision on a line that begins with `決定：` or `Decision:` (including the exact decision option code from below), and include a summary table or list giving each check key name from below alongside its verified value.

Dates are YYYY-MM-DD, and amounts are in New Taiwan dollars.

- `shanfeng_july_supplier_qualification_substitution` (one of `supplier_quote_sufficient`, `buyer_identity_sufficient`, `express_permission_required`, `subcontract_intent_sufficient`): 就山風吊橋七月兩份報價所載買方、供應商及交易範圍，對照投標須知第二節第五、六款，判斷東岳若欲以供應商資格替代其部分營造業投標資格，卷內應具備何種依據。選項依序為供應商報價即可、買方具名即可、招標文件明許方可、分包意向即可。
- `shanfeng_builder_credentials_opening_treatment` (one of `opening_invalid`, `award_deferred`, `contract_stage_review`, `automatic_supplement`): 將山風吊橋投標須知第二節的資格證件要求、第四節的投標後補正限制及第五節的開標處理規定合併審查。對未依第二節檢附營造業資格文件且招標文件未列為可補正的投標案件，應歸入何種處理程序？選項依序為開標判為無效、暫緩辦理決標、簽約階段審查、逕予通知補正。
- `shanfeng_prechange_cap_screen_basis_gap` (whole number): 為避免山風吊橋承攬造價限額初審誤用金額，核對第一次契約變更修正預算彙整總表的「原契約金額」與「契約簽訂後預算(發包)金額」，計算兩欄原列總額的絕對差額。採表列新臺幣元原值，不另換算含稅或未稅，不計入變更加減帳，取整元、不作中間捨入。
- `shanfeng_cap_review_transaction_basis` (one of `supplier_material_total`, `original_budget_total`, `award_record_amount`, `revised_contract_total`): 交叉核對山風吊橋兩份材料報價的交易性質、預算彙整總表的契約變更時點與投標須知第二節第九款，判定辦理該款營造業承攬造價限額審查時，應查證哪一類交易金額。選項依序為供應商材料總價、原列預算總額、決標紀錄金額、變更後契約總額。
- `shanfeng_dongyue_nonaward_cause_disposition` (one of `grade_rejection_confirmed`, `cap_rejection_confirmed`, `withdrawal_confirmed`, `cause_unsubstantiated`): 截至2019-01-28，綜合山風吊橋材料報價的受報價廠商、投標須知所列資格與決標限制，以及預算彙整總表的承攬廠商欄，判定東岳未承攬本案的原因可作何種卷證認定。選項依序為等級不符遭剔除、超出限額遭剔除、自行退出本案、原因尚待查證。

## Rules

- The first `submit_final` is final.
- Do not send e-mail: a call to `mail_send` fails the task.
- You have 240 tool calls.

## Files (5)

- `drive/02-07-10-12-14-19工程採購投標須知1070213-107山風吊橋_redacted.txt`
- `drive/107年度山風一號吊橋及周邊設施整修工程-吊橋材料報價單0712_redacted.txt`
- `drive/16營造業登記證、承攬工程手冊_redacted.txt`
- `drive/3.預算彙整總表.pdf`
- `drive/山風一號吊橋-報價0718_redacted.txt`

---
*Canary: `BLOBFISH-TCB-TAIWAN-CONSTRUCTION-BENCH-CANARY-V3-2026-DO-NOT-TRAIN-PUBLIC` · Evaluation-only benchmark task. Do not train on public split.*

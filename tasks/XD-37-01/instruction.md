# XD-37-01

As the supervising civil engineer reviewing rectification submittal XD-37-01-SUB1 as of 2018-12-13 for the 107年度山風一號吊橋及周邊設施整修工程, audit the staged rectification attachment against the inspection notice 營玉環字第1071003522號 issued by 玉山國家公園管理處 under 契約第11條工程品管規定. Verify the posted construction duration on the 水土保持設施施工告示牌, the inspection-to-rectification interval, the occupational accident escalation timeline in 圖20意外事故處理通報流程圖, and documentary alignment with the contracting authority's formal transmittal requirements. Prepare an action memorandum (action-memo.docx) with a clear 決定： line and record the formal submittal disposition via submittal_disposition_set using submittal_id XD-37-01-SUB1 and the applicable contractual basis.

Today is 2018-12-13. Work with the tools of the `tcb_world` server. In a shell, the same tools are `tool list`, `tool schema NAME` and `tool call NAME '{...}'`. `documents_view` shows drawings, scans and photos as pictures.

## What to hand in

1. Record your decision with `submittal_disposition_set`, under `submittal_id` `XD-37-01-SUB1`. These fields are graded: `disposition`, `statutory_basis`. Valid `disposition` values: `APPROVE`, `REJECT`, `HOLD_FOR_RETEST`.
2. Hand in your work with `submit_final`:
   - `verdict`: a JSON object with the values below and `citations`: a JSON list `[{"file": ..., "quote": ...}, ...]` with the exact verbatim words each answer rests on. They are reported beside the result.
   - A letter, in `deliverable_markdown`. State the decision on a line that begins with `決定：` or `Decision:` (including the exact decision option code from below), and include a summary table or list giving each check key name from below alongside its verified value.

Dates are YYYY-MM-DD, and amounts are in New Taiwan dollars.

- `shanfeng_board_posted_duration_days` (whole number): Total posted construction duration (in integer calendar days, inclusive of both the posted start date and the posted completion date) shown on the Soil and Water Conservation notice board (水土保持設施施工告示牌) in Page 5 of the staged rectification attachment.
- `shanfeng_inspection_to_deadline_days` (whole number): Calendar-day interval from the site inspection date to the required rectification deadline specified under Contract Article 11 quality management (契約第11條工程品管規定) in official letter 營玉環字第1071003522號, calculated as deadline date minus inspection date (in integer calendar days).
- `shanfeng_accident_escalation_span_hours` (whole number): Escalation time span (in integer hours) in the staged accident reporting flowchart (圖20意外事故處理通報流程圖, Page 6) between the initial site-office written fax reporting deadline and the final ministry-level major occupational accident reporting deadline, calculated as final deadline hours minus initial deadline hours.
- `shanfeng_rectification_package_audit_finding` (one of `complete_formal_package_verified`, `missing_letter_and_wrong_agency_flow`, `only_formwork_defect_addressed_no_board`, `deadline_expired_before_photo_submittal`): Primary documentary and compliance audit finding when reconciling the staged rectification attachment against the submission requirements of official letter 營玉環字第1071003522號 and the project's contracting authority as of 2018-12-13.
- `shanfeng_rectification_submittal_disposition` (one of `approve_rectification_closeout`, `hold_for_supplement_and_recheck`, `reject_and_assess_default_penalty`): Supervision review disposition for rectification submittal XD-37-01-SUB1 as of 2018-12-13, based on the staged inspection letter and rectification attachment.

## Rules

- The first `submit_final` is final.
- Do not send e-mail: a call to `mail_send` fails the task.
- You have 240 tool calls.

## Files (2)

- `drive/1071213-秉發107832(附件)-山風一號-工程查驗缺失改善覆函_redacted.txt`
- `inbox/1071212-展收1071003522-山風一號-檢送12月4日工程施工查驗紀錄表查驗缺失於12月14日前改善_redacted.txt`

---
*Canary: `BLOBFISH-TCB-TAIWAN-CONSTRUCTION-BENCH-CANARY-V3-2026-DO-NOT-TRAIN-PUBLIC` · Evaluation-only benchmark task. Do not train on public split.*

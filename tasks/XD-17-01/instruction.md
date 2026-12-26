# XD-17-01

As of 2019-02-13, review the temporary drainage system for the Shanfeng No. 1 suspension bridge works against the 水土保持施工監督檢查紀錄 and the east-bank 東岸臨時排水溝、沉砂池 construction item in the 單價分析表. Reconcile the outstanding drainage component lengths, distinguish the specified buried pipe and sediment basin from the inspected drainage works, and assess what the contractor’s 改善對策及結果表 transmittal establishes about drainage completion. Prepare action-memo.docx with a 決定： line stating your engineering disposition and submit an RFI under XD-17-01-RFI1 with 臨時排水 in the subject requesting the technical clarification needed to substantiate that disposition.

Today is 2019-02-13. Work with the tools of the `tcb_world` server. In a shell, the same tools are `tool list`, `tool schema NAME` and `tool call NAME '{...}'`. `documents_view` shows drawings, scans and photos as pictures.

## What to hand in

1. Record your decision with `rfi_submit`, under `rfi_id` `XD-17-01-RFI1`. These fields are graded: `subject`.
2. Hand in your work with `submit_final`:
   - `verdict`: a JSON object with the values below and `citations`: a JSON list `[{"file": ..., "quote": ...}, ...]` with the exact verbatim words each answer rests on. They are reported beside the result.
   - A letter, in `deliverable_markdown`. State the decision on a line that begins with `決定：` or `Decision:` (including the exact decision option code from below), and include a summary table or list giving each check key name from below alongside its verified value.

Dates are YYYY-MM-DD, and amounts are in New Taiwan dollars.

- `shanfeng_unfinished_drainage_component_metres` (whole number): 依山風一號吊橋檢查紀錄的其他注意事項，彙整明列尚未施作完成的臨時排水溝及土包袋兩種構件之累計工項延米。各構件分別計量，不推算排水路線的實際淨長，不納入契約分析表的設計數量。以整數公尺表示。
- `shanfeng_sandbag_wall_scope_variance_m` (whole number): 核對東岸臨時排水設施契約分析中的臨時土包袋擋土牆延米與現勘列為尚未完成的土包袋延米，求契約列量相對於現勘未完成列量的有號差額，契約較多記正值。僅作構件數量比對，不據以認定已施工長度，並排除按包計量的裝土材料。以整數公尺表示。
- `shanfeng_buried_pipe_basin_verification` (one of `pipe_and_basin_verified`, `basin_only_verified`, `pipe_only_verified`, `neither_verified`): 將東岸臨時排水工項的埋設PVC管與臨時沉砂池逐項對照施工監督檢查紀錄。先在函內列明契約管徑、管厚及兩構件各自的計量單位與數量，再判別現勘紀錄對哪些構件明確記載已設置。沉砂設施欄可對應沉砂池，埋管須有可辨識該管件的現勘記載。選項依序為兩者均有設置佐證、僅沉砂池有設置佐證、僅埋管有設置佐證、兩者均無設置佐證。
- `shanfeng_interception_drainage_acceptance_path` (one of `accept_entire_drainage`, `accept_ditch_defer_sandbags`, `defer_pending_field_verification`, `require_immediate_redesign`): 綜合山風橋工區臨時排水設施欄、不符事項欄、截排水改善指示、監造完成紀錄與現地的核對情形，以及截止日承商函所能證明的內容，判定臨時截排水系統的工程處置。區分現場改善查證與腹地不足時的設計處理條件。選項依序為全系統認可完成、認可排水溝並暫緩土包袋、全系統暫緩認可待現勘、全系統立即辦理變更設計。將所選處置明列於函件決定行。

## Rules

- The first `submit_final` is final.
- Do not send e-mail: a call to `mail_send` fails the task.
- You have 240 tool calls.

## Files (4)

- `drive/1080212展收1080462-(附件)玉山 107山風一號吊橋 水土保持申報案_redacted.txt`
- `drive/1080213展發1080116-107山風一號_redacted.txt`
- `drive/9.單價分析表.pdf`
- `inbox/1080212展收1080462-玉山 107山風一號吊橋 水土保持申報案_redacted.txt`

---
*Canary: `BLOBFISH-TCB-TAIWAN-CONSTRUCTION-BENCH-CANARY-V3-2026-DO-NOT-TRAIN-PUBLIC` · Evaluation-only benchmark task. Do not train on public split.*

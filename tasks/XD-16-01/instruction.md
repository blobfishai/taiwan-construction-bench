# XD-16-01

As of 2026-01-12, review the east-wall 配電設備 and 地下管線 interface for the 長良園區圍牆整建工程 before coordinating foundation excavation. Reconcile the contractor’s 現況問題釋疑 with the supervisor’s 現勘釋疑, establish the chronology of the electrical interface review, and assess what the papers substantiate about horizontal routing and vertical clearance against the 柱基礎 and 地樑. Record your calculations and findings in workpaper.xlsx and submit RFI XD-16-01-RFI1 with 配電設備 in the subject, requesting the supporting information needed to resolve the interface.

Today is 2026-01-12. Work with the tools of the `tcb_world` server. In a shell, the same tools are `tool list`, `tool schema NAME` and `tool call NAME '{...}'`. `documents_view` shows drawings, scans and photos as pictures.

## What to hand in

1. Record your decision with `rfi_submit`, under `rfi_id` `XD-16-01-RFI1`. These fields are graded: `subject`.
2. Hand in your work with `submit_final`:
   - `verdict`: a JSON object with the values below and `citations`: a JSON list `[{"file": ..., "quote": ...}, ...]` with the exact verbatim words each answer rests on. They are reported beside the result.
   - A workbook, in `workpaper_sheets` (or a file in `workpaper_xlsx_b64`). Give each calculated value its own row whose label includes its exact check key from below (e.g. `key_name`), and calculate it with an Excel formula from its inputs.

Dates are YYYY-MM-DD, and amounts are in New Taiwan dollars.

- `changliang_power_route_inspection_elapsed_days` (whole number): Determine how many calendar days of the 長良園區 construction period had elapsed when the east-wall 配電設備 interface was examined at the documented joint site inspection. Use the actual 開工 date and 現勘 date in the supervisor’s correspondence, excluding the commencement date and including the inspection date. Report exact whole calendar days.
- `changliang_east_utility_reply_elapsed_days` (whole number): Reconcile the contractor’s outgoing request concerning the east-wall 配電設備 with the supervisor’s written 地下管線 response. Calculate the elapsed calendar days between their respective 發文日期, excluding the request date and including the response date. Report exact whole calendar days without counting duplicate copies of the request.
- `changliang_east_power_disposition_basis` (one of `現勘認定地下管線避開施工路徑`, `現勘決議配電設備配合拆除移設`, `現勘決議地下管線原位包覆保護`, `現勘要求配電設備另案辦理停電`): Reconcile the contractor’s combined east, west and north wall obstruction inquiry with the corresponding item in the supervisor’s reply. Which disposition specifically governs the east-wall 配電設備 and its underground connection after separating the instructions applicable to the other obstructions?
- `changliang_cable_foundation_clearance_evidence` (one of `已有管線埋深及基礎底標高可供核算`, `已有管線平面座標及地樑剖面可供套繪`, `僅有路徑判斷且欠缺埋深及基礎標高`, `已有管線實測位置及地樑淨距查驗紀錄`): Audit the evidentiary basis for verifying vertical clearance between the east-wall 地下管線 and the proposed 柱基礎及地樑. Read the electrical disposition together with the GL and terrain-dependent foundation instructions. Which description accurately characterizes the geometric information available in the staged correspondence for a clearance calculation?
- `changliang_east_line_excavation_verification` (one of `採板頂水平齊高作為管線埋深查核基準`, `以土方平衡結果代替地下管線位置測量`, `依圍牆板厚及柱距直接推定管線安全距離`, `將管線位置與現況測量及地樑埋深套核`): For the east-wall electrical interface RFI, reconcile the supervisor’s instructions on 現況測量, the treatment of changes in ground level, the purpose of the 方格網法 calculation and the stated underground routing assessment. Which verification approach would establish whether the proposed excavation geometry is compatible with the underground electrical installation?

## Rules

- The first `submit_final` is final.
- Do not send e-mail: a call to `mail_send` fails the task.
- You have 240 tool calls.

## Files (2)

- `drive/1150112-鑫收-隆長001-0108現勘釋疑_redacted.txt`
- `inbox/1150108-1150108001號-有關工程現況問題釋疑.docx`

---
*Canary: `BLOBFISH-TCB-TAIWAN-CONSTRUCTION-BENCH-CANARY-V3-2026-DO-NOT-TRAIN-PUBLIC` · Evaluation-only benchmark task. Do not train on public split.*

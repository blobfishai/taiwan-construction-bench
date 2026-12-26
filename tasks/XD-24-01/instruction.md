# XD-24-01

As of 2026-01-15, prepare workpaper.xlsx for the 114年度玉里分院長良園區圍牆整建工程 correspondence register. Reconcile the contractor’s 工程現況問題釋疑函 with the supervising consultant’s 現勘釋疑函 using the project title, issuance details, distribution lists and question sequence, and calculate the response interval and authorized material-processing area. Record the follow-up disposition for the earthwork, drainage and wire-installation questions, distinguishing the contractor’s requests from the written 現勘決議. Submit an RFI under XD-24-01-RFI1 with 土方 in the subject to clarify the evidence required for closing the earthwork issue.

Today is 2026-01-15. Work with the tools of the `tcb_world` server. In a shell, the same tools are `tool list`, `tool schema NAME` and `tool call NAME '{...}'`. `documents_view` shows drawings, scans and photos as pictures.

## What to hand in

1. Record your decision with `rfi_submit`, under `rfi_id` `XD-24-01-RFI1`. These fields are graded: `subject`.
2. Hand in your work with `submit_final`:
   - `verdict`: a JSON object with the values below and `citations`: a JSON list `[{"file": ..., "quote": ...}, ...]` with the exact verbatim words each answer rests on. They are reported beside the result.
   - A workbook, in `workpaper_sheets` (or a file in `workpaper_xlsx_b64`). Give each calculated value its own row whose label includes its exact check key from below (e.g. `key_name`), and calculate it with an Excel formula from its inputs.

Dates are YYYY-MM-DD, and amounts are in New Taiwan dollars.

- `changliang_jan08_request_jan12_reply_register` (one of `鑫榮圍字第1150108001號 → 115隆（長良）字第1150112001號`, `115隆（長良）字第1150112001號 → 鑫榮圍字第1150108001號`, `鑫榮圍字第1150108001號 → 鑫榮圍字第1150108001號`, `115隆（長良）字第1150112001號 → 115隆（長良）字第1150112001號`): Which ordered pair belongs in the 長良園區圍牆釋疑 register as the originating contractor letter followed by the consultant’s substantive response? Reconcile the issuing parties, project title, question sequence and original/copy distribution against each letter’s own 發文字號.
- `changliang_site_query_reply_elapsed_days` (whole number): Calculate the elapsed calendar days from issuance of the contractor’s 長良圍牆施工疑義函 to issuance of the matching consultant response. Use the respective 發文日期, excluding the originating date and including the response date. Report exact whole days.
- `changliang_southeast_staging_authorized_m2` (whole number): Reconcile the contractor’s requested dimensions for the 院內東南面置料及加工用區 with the consultant’s written disposition. What rectangular area may be entered as authorized in the site follow-up register? Report exact whole square metres without double-counting distributed copies.
- `changliang_excavation_evidence_followup` (one of `施工廠商提方格網土方計算式，供設計單位核實`, `設計單位提方格網土方計算式，供施工廠商核實`, `施工廠商提技師結構計算函，供設計單位核實`, `施工廠商提現場整地施工方案，供保全單位核實`): For the contractor’s 土方挖除數量不足 objection, which responsible party, documentary deliverable and reviewing party should be recorded for follow-up under the consultant’s item-specific 現勘回覆? Distinguish this obligation from the responses about ground levels and structural design.
- `changliang_ditch_wire_joint_disposition` (one of `水溝不予施作，刺絲網併圍牆工程施工整理`, `水溝重新施作，刺絲網併圍牆工程施工整理`, `水溝不予施作，刺絲網另案增列施工費用`, `水溝重新施作，刺絲網另案增列施工費用`): Reconcile the contractor’s questions about the narrower and shallower drainage section and the allegedly omitted 刮刀刺網費用 with their respective consultant responses. Which paired scope disposition should be entered in the 長良圍牆現勘追蹤表?

## Rules

- The first `submit_final` is final.
- Do not send e-mail: a call to `mail_send` fails the task.
- You have 240 tool calls.

## Files (2)

- `drive/1150112-鑫收-隆長001-0108現勘釋疑_redacted.txt`
- `inbox/1150108-1150108001號-有關工程現況問題釋疑.docx`

---
*Canary: `BLOBFISH-TCB-TAIWAN-CONSTRUCTION-BENCH-CANARY-V3-2026-DO-NOT-TRAIN-PUBLIC` · Evaluation-only benchmark task. Do not train on public split.*

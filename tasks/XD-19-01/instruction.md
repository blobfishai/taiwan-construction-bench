# XD-19-01

As of 2023-08-03, prepare an engineering review letter (action-memo.docx) for the 大分山屋廁所改善施工圖 under the 112年八通關越道東段設施整修工程. Reconcile the drawing identification and correspondence chain, establish the scope and authority of the documented review, and determine what disposition the project team can substantiate for the 初版施工圖. State your conclusion on a 決定： line and submit RFI XD-19-01-RFI1 with 施工圖 in the subject to clarify the outstanding documentary requirements for releasing the drawing.

Today is 2023-08-03. Work with the tools of the `tcb_world` server. In a shell, the same tools are `tool list`, `tool schema NAME` and `tool call NAME '{...}'`. `documents_view` shows drawings, scans and photos as pictures.

## What to hand in

1. Record your decision with `rfi_submit`, under `rfi_id` `XD-19-01-RFI1`. These fields are graded: `subject`.
2. Hand in your work with `submit_final`:
   - `verdict`: a JSON object with the values below and `citations`: a JSON list `[{"file": ..., "quote": ...}, ...]` with the exact verbatim words each answer rests on. They are reported beside the result.
   - A letter, in `deliverable_markdown`. State the decision on a line that begins with `決定：` or `Decision:` (including the exact decision option code from below), and include a summary table or list giving each check key name from below alongside its verified value.

Dates are YYYY-MM-DD, and amounts are in New Taiwan dollars.

- `batong_dafen_initial_drawing_chain_identity` (one of `same_initial_drawing`, `different_site_drawings`, `successive_drawing_revisions`, `unresolved_document_link`): 就大分山屋廁所施工圖卷宗的里程標示差異，比對廠商函主旨、監造函主旨及監造函所引來文，判定兩函所涉送審標的與版次的關係。選項依序為同一標的之同一初版、不同工址之施工圖、同一標的之前後版次、現有資料無法串聯。
- `batong_dafen_original_recipient_flow` (one of `contractor_architect_contractor`, `contractor_owner_architect`, `architect_owner_contractor`, `contractor_architect_owner`): 依大分廁所初版送審函與後續審查函的發函身分、受文者及正副本分送紀錄，重建由原送件者開始、經受理審查者至審查意見正本收受者的公文流向。選項依序為廠商至監造至廠商、廠商至機關至監造、監造至機關至廠商、廠商至監造至機關。
- `batong_dafen_frame_review_release_scope` (one of `frame_released_joints_pending`, `whole_drawing_resubmit`, `joint_detail_only_filing`, `whole_drawing_conditionally_released`): 對照廠商實際提送的圖件範圍與監造函對骨架構件、接合方式及後續提送程序的完整敘述，判定監造意見對初版施工圖的審查效力。選項依序為骨架准用而接合待審、整份施工圖補正重送、僅須補送接合資料存查、整份施工圖附條件准用。
- `batong_dafen_park_office_assent_evidence` (one of `owner_direct_assent`, `owner_delegated_assent`, `owner_copy_record_only`, `owner_direct_rejection`): 綜合兩函中玉山國家公園管理處的分送地位、審查文字的出具者及可查得的授權依據，判斷目前卷證能證明的機關意思表示層級。選項依序為機關直接表示同意、機關授權監造代為同意、僅有機關副本分送紀錄、機關直接表示駁回。
- `batong_dafen_initial_shop_drawing_release_decision` (one of `release_full_initial_drawing`, `release_frame_scope_only`, `hold_for_corrected_submission`, `close_as_final_rejection`): 截至2023-08-03，依初版送審標的、監造審查意見及機關核定證據，決定大分山屋廁所施工圖管制簿應採取的處置，並於函稿決定行明確表達。選項依序為初版全圖放行施工、限骨架部分放行施工、暫緩放行待補正送審、終局駁回並結案。

## Rules

- The first `submit_final` is final.
- Do not send e-mail: a call to `mail_send` fails the task.
- You have 240 tool calls.

## Files (2)

- `drive/郭建所字第112130號-大分山屋廁所改善施工圖(退件_redacted.txt`
- `inbox/1120713-1120713001檢送42.3K大分廁所整修施工圖一式三份正_redacted.txt`

---
*Canary: `BLOBFISH-TCB-TAIWAN-CONSTRUCTION-BENCH-CANARY-V3-2026-DO-NOT-TRAIN-PUBLIC` · Evaluation-only benchmark task. Do not train on public split.*

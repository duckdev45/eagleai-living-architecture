# ADR-0009: Agent Core 責任分工與 runtime 綁定的提案 metadata
- Status: RECORDED
- Date: 2026-12-16
- Approver:
- Evidence: EV-SBX-FR-FREEZE, EV-DUCK-1216-HANDOFF
- Affects: sbx.fr-agent-integration, target.product-agent-runtime, fr.agent-core-spec
- Amends: ADR-0007（Client-Draft 一句：模型不再產生 base／proposalId）
- Scope: 記錄 sandbox f73b8bf 已實作並驗證的架構決策；不代表 Duck 正式核准。產品介面、正式資料外送、部署與產品驗收仍各自需要證據；ADR-0007 其他介面仍待 Jared／Lee 對齊
- Approval-Source:

## Context
FR Agent Core 在 sandbox 完成第一階段並凍結（f73b8bf）。實作中反覆出現的失敗（模型誤判「用了舊版本」、為確認已完成的操作多呼叫模型、模型照抄 runtime 已知的欄位）都追到同一個原因：模型被要求判斷或複製本來由程式決定的事。

## Decision
1. Agent Core 維持純 TypeScript、in-process tools，經 BackendPort 接後端；執行時只依賴 AI SDK 與 schema 函式庫。
2. 工具分三類：Read、Client-Draft、Server Action；不可用的工具不註冊，原因交給模型說明一次。
3. LLM 負責意圖、語言、推理、提案的業務欄位與回答。
4. Agent Core 負責每輪驗證 Context、依權限註冊工具、輸入驗證與 pre-check、綁定 proposalId 與 base（＝該輪驗證過的 Working Copy，不是最新版）、model-facing history 投影、UI parts、預算與逾時。
5. Backend 負責資料權威、授權、Approval 執行與 idempotency／對帳。
6. Editor 負責 Working Copy、Preview、Accept／Undo、套用時的 stale 最終判定，以及多步續跑判斷。
7. 原始 UI messages 不被修改；送給模型的是投影（兩個 Client-Draft 工具拿掉 runtime metadata，保留 tool id 與結果狀態），投影版本納入 prompt 身分雜湊。持久化的 audit 紀錄尚未實作（沒有 Threads API）。
8. 編輯器已決定的結果（applied／discarded／stale／rejected）就是 tool output，不再為了確認而呼叫模型；Approval 回應仍續送給 server 執行。
9. 只有在提案已套用、且模型標示還有後續變更時才續跑；每個 request 有硬上限，模型之後已回答就不續。
10. Agent 的提案套用走編輯器既有的操作，不另建平行的 AI 編輯器。
11. 不提早引入 MCP、Redis、Worker、Planner、Workflow Engine 或獨立服務（Planner、Workflow Engine 依 DRI 交接）。第二個獨立 Agent Host 需要共用同一組 tools 時，再比較 shared package、internal service、MCP（tool 維持 schema＋純函式，可包成 MCP，但不依賴 MCP）。

修正 ADR-0007：Client-Draft 工具的模型輸入只有業務欄位，base 與 proposalId 由 runtime 建立。report_reword：模型給 {target, text, more?}，runtime 組成 {proposal, more?}（proposal 即 fr.edit-proposal）。report_add_observation：模型給 {description, more?}，runtime 組成 {base, description, more?}，proposalId 放在 diff part。兩者的 base 都綁定提案當輪驗證過的 Working Copy，瀏覽器在 Accept 時重驗。Read 與 Action 工具不在此列：Procore push 的 approval binding 仍是必要輸入。Server 會讀 ClientContext 帶來的 Working Copy 文字做 pre-check，但不保存、不套用；ClientContext 仍只是提示，不是授權。

## Consequences
- 驗收分三段記錄，不互相推導：Engineering Baseline（READY）、LLM Quality Acceptance（PARTIAL）、Production Integration（PENDING）。
- prompt、工具描述或歷史投影任一改變，舊 eval 分數作廢。
- 續跑上限目前在瀏覽器端；其他 client（FR Web）必須實作同一規則。

## Open
語意保留（改寫不得新增要求）、Undo 與對話歷史同步、完整真實模型 eval、產品整合（FR Web、PMS /v1/agent/*、Procore）都未完成，見 GAP-025、GAP-026。

## Status history
- 2026-12-16 APPROVED → RECORDED：Duck 指示：記錄已實作及驗證的決策，不代表正式核准（EV-DUCK-1216-KD-DECISIONS）

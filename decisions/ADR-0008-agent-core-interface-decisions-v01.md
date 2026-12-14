# ADR-0008: Agent Core 介面決策 v0.1（Duck 已確認的原則）
- Status: APPROVED
- Date: 2026-12-14
- Approver: Duck（DRI，2026-12-14 任務指示）
- Evidence: EV-DUCK-1214-IFACE, EV-AGENT-CORE-SPEC-V01, EV-AI-SDK-V7-STATIC, EV-PROTO-FWR3
- Affects: target.product-agent-runtime, target.pms-agent-api, target.fr-procore-adapter, fr.agent-core-spec

## Context
ADR-0007 提出介面契約（仍為 PROPOSED，待 Jared／Lee 對齊）。Duck 接受草案並決定 v0.1 的設計原則。本 ADR **只記錄已確認的原則**；具體數值與介面細節是候選，待 Jared／Lee 確認，不代表已實作。

## Decision（已確認的原則）
- 模型以依賴注入取得；從單一公司核准 Provider 開始，不做多模型平台。未確認資料處理授權前，不送真實報告內容給外部模型。
- E2E 短期拆成 Edit 與 Export（既有已發行報告）平行；Revision Safety 與資料完整性驗收完成後，才加入**人工** Issue Revision。本期不新增 Agent-driven Issue Approval。
- Push 核准由後端在建立、確認、執行三個時點重新驗證身份、權限、案場與版次；不得以既有 Email 權限直接替代 Procore 授權政策。
- Thinking 只顯示固定步驟與 tool progress，不顯示原始模型推理。
- Approval 有期限；已執行或狀態 UNKNOWN 的操作不因期限到期而自動重送。
- Agent 對話為私人、跨頁持久化，不提供跨使用者分享；不自行設定正式刪除機制。
- Unified Approval Contract 獨立於 SDK；只維護一套 AI SDK runtime（不同時支援 v6／v7）。

## 候選（不在本決定內，待 Jared／Lee 確認）
核准者規則「報告作者或建案 OWNER」；PENDING 30 分鐘、核准後 10 分鐘內開始執行；AI SDK v7（ai@7.1.5）為優先候選，實裝驗證後才鎖版。

## Open
資料處理授權（D-MODEL-1）、核准 Provider、Thread／Audit 保存期限、Procore 目的位置與 opId 存放（D-PC-1／2）、Procore 執行位置。

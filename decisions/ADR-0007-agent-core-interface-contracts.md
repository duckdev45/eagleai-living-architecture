# ADR-0007: Agent Core 介面契約
- Status: PROPOSED
- Date: 2026-12-14
- Approver:
- Evidence: EV-AGENT-CORE-SPEC, EV-AGENT-CORE-SPEC-CHECK, EV-FR-LAB-HANDOFF, EV-SANDBOX-PROCORE
- Affects: target.product-agent-runtime, target.pms-agent-api, target.fr-procore-adapter, fr.agent-core-spec

## Context
ADR-0006 定了 runtime 與位置；Jared（UI）、Lee（REST）需要可以各自開發的契約。

## Decision（提案，待 Duck 拍板）
- Context Envelope 分三層：ClientContext（提示）、ServerContext（以使用者本人 PMS token 驗證；不用服務帳號）、DerivedContext。
- Tool 三類：Read（Next server → PMS）、Client-Draft（模型產生 fr.edit-proposal，瀏覽器驗證與套用，server 不碰 Working Copy）、Server Action（prepare 建立後端 PENDING ApprovalRequest → 需核准的 tool → 後端 decision 重新驗證 → execution）。
- AI SDK 的 approval 回應只是意圖訊號；授權與狀態只在後端（PMS /v1/agent/*）。
- UI 以 AI SDK data part（data-progress、data-entity、data-approval、data-reword-diff、data-notice）溝通；agent-core 不 import React。
- 沿用 FR Lab 凍結資產：edit-proposal、export-plan、approval、opId、對帳狀態。

## Open
E2E 缺「發行修訂版」一步（依賴 PMS B1–B3）；Procore 執行位置；誰能核准；Open Items 定義。見 ~/fr-agent-core-spec/INTEGRATION-CHECKLIST.md。

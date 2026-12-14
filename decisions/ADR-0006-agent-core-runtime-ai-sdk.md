# ADR-0006: 產品 Agent Core runtime：Vercel AI SDK Core，放在 pms-field-report-web
- Status: APPROVED
- Date: 2026-12-14
- Approver: Natt（Duck 於 2026-12-14 任務指示轉述）
- Evidence: EV-NATT-1214
- Affects: target.product-agent-runtime

## Context
GAP-014：正式產品的 agent runtime／SDK 未定；ADR-0004 的 FR Phase 0 方案未選型。

## Decision
- Duck 為 DRI：`src/agent-core/`、Tool Contract、Context Envelope、Unified Approval Contract，以及 Jared UI 與 Lee REST API 之間的介面。
- 正式 runtime 採 Vercel AI SDK Core。
- 先放在 `pms-field-report-web` 單一 repo；Phase 1 才考慮抽成 `eagle-agent-service`。
- 不解凍 AIR、CDC、FR Lab；不建立新 Runner。

## Consequences
- `agent-core` 不得 import React／Next，才能在 Phase 1 整包搬出。
- 模型供應商、資料外送（D-MODEL-1）不在本決定內，仍待決。
- 介面細節見 ADR-0007（提案）。
